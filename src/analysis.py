import pandas as pd
import pandas as pd
import geopandas as gpd
from sklearn.preprocessing import MinMaxScaler
from sklearn.cluster import KMeans

# -----------------------------------
# load datasets 
# -----------------------------------
bounds = gpd.read_file("data/raw/neighbourhood_boundaries.geojson")
boba = gpd.read_file("data/raw/boba_shops_toronto.geojson")
profiles = pd.read_excel("data/raw/toronto_neighbourhood_profiles.xlsx")

# -----------------------------------
# transpose table so rows = neighbourhoods and columns = variables
# -----------------------------------
profiles_t = (
    profiles
    .set_index("Neighbourhood Name")
    .T
    .reset_index()
    .rename(columns={"index": "neighbourhood_name"})
)

profiles_t.columns = profiles_t.columns.str.strip()  # remove whitespace from column names
profiles_t["neighbourhood_name"] = profiles_t["neighbourhood_name"].str.strip()

# -----------------------------------
# spatial join assigns each boba shop to a neighbourhood
# -----------------------------------
boba_with_neigh = gpd.sjoin(
    boba,
    bounds,
    how="left",
    predicate="within"
)

# clean neighbourhood names from spatial data (remove trailing ID like "(31)")
boba_with_neigh["AREA_DESC"] = (
    boba_with_neigh["AREA_DESC"]
    .str.replace(r"\s*\(\d+\)$", "", regex=True)
    .str.strip()
)

# -----------------------------------
# count number of boba shops per neighbourhood
# -----------------------------------
boba_counts = (
    boba_with_neigh
    .groupby("AREA_DESC")
    .size()
    .reset_index(name="boba_shop_count")
)

# rename to match profiles table
boba_counts = boba_counts.rename(
    columns={"AREA_DESC": "neighbourhood_name"}
)

# -----------------------------------
# selecting and cleaning up relevant demographic variables to later merge with boba_counts
# -----------------------------------
visible_minority_chinese_col = profiles_t.columns[1645]  # manually select Chinese in Visible Minority section because there are duplicate names

profiles_clean = profiles_t[[
    "neighbourhood_name",
    "Total - Age groups of the population - 25% sample data",
    "15 to 19 years",
    "20 to 24 years",
    "25 to 29 years",
    "Median age of the population",
    "South Asian",
    visible_minority_chinese_col,
    "Southeast Asian",
    "West Asian"
]].copy()

# combining age groups
profiles_clean["age_15_29"] = (
    profiles_clean["15 to 19 years"] +
    profiles_clean["20 to 24 years"] +
    profiles_clean["25 to 29 years"]
)

# renaming columns for clarity 
profiles_clean = profiles_clean.rename(columns={
    "Total - Age groups of the population - 25% sample data": "population_total",
    "Median age of the population": "median_age",
    "South Asian": "south_asian_population",
    visible_minority_chinese_col: "chinese_population",
    "Southeast Asian": "southeast_asian_population",
    "West Asian": "west_asian_population"
})

# combining asian demographics 
profiles_clean["asian_population"] = (
    profiles_clean["south_asian_population"] +
    profiles_clean["chinese_population"] +
    profiles_clean["southeast_asian_population"] +
    profiles_clean["west_asian_population"]
)

# don't need these anymore after combining age groups into age_15_29
profiles_clean = profiles_clean.drop(columns=[
    "15 to 19 years",
    "20 to 24 years",
    "25 to 29 years"
])

# -----------------------------------
# merge demographics with boba shop counts
# -----------------------------------
analysis_df = profiles_clean.merge(
    boba_counts,
    on="neighbourhood_name",
    how="left"
)

# produce 0 for neighbourhoods with no boba shops
analysis_df["boba_shop_count"] = (
    analysis_df["boba_shop_count"]
    .fillna(0)
    .astype(int)
)

# normalize boba shop count by population
analysis_df["boba_shops_per_10k"] = (
    analysis_df["boba_shop_count"] / analysis_df["population_total"]
) * 10_000

# -----------------------------------
# ml: scoring + kmeans clustering (unsupervised models)
# -----------------------------------
scaler = MinMaxScaler()  # scale variables for youth demand, cultural demand, and supply

analysis_df[
    [
        "age_15_29_norm",
        "asian_population_norm",
        "boba_shops_per_10k_norm"
    ]
] = scaler.fit_transform(
    analysis_df[
        [
            "age_15_29",
            "asian_population",
            "boba_shops_per_10k"
        ]
    ]
)

# underserved score (higher score = more opportunity)
# youth demand = 40% weight
# cultural demand = 40% weight
# more boba shops -> lower score, penalty weight for supply = 20%
analysis_df["underserved_score"] = (
    analysis_df["age_15_29_norm"] * 0.4 +
    analysis_df["asian_population_norm"] * 0.4 -
    analysis_df["boba_shops_per_10k_norm"] * 0.2
)

# -----------------------------------
# k means clustering
# -----------------------------------
X = analysis_df[
    [
        "age_15_29_norm",
        "asian_population_norm",
        "boba_shops_per_10k_norm"
    ]
]

kmeans = KMeans(n_clusters=4, random_state=42)  # 4 clusters, reproducible results
analysis_df["cluster"] = kmeans.fit_predict(X)

# -----------------------------------
# interpret the clusters
# -----------------------------------
cluster_summary = (
    analysis_df
    .groupby("cluster")[
        [
            "age_15_29",
            "asian_population",
            "boba_shops_per_10k",
            "underserved_score"
        ]
    ]
    .mean()
    .round(2)
)

print(cluster_summary)

# -----------------------------------
# fix known neighbourhood name mismatches
# (force ML names to match GeoJSON AREA_DESC)
# -----------------------------------
name_fixes = {
    "Parkwoods-O'Connor Hills": "O'Connor-Parkview",
    "Danforth-East York": "Danforth East York",
    "East End Danforth": "East End-Danforth",
    "Taylor Massey": "Taylor-Massey"
}

analysis_df["neighbourhood_name"] = (
    analysis_df["neighbourhood_name"]
    .replace(name_fixes)
)

# -----------------------------------
# final dataset to be used in tableau (drops unnecessary ones)
# -----------------------------------
final_columns = [
    "neighbourhood_name",
    "population_total",
    "median_age",
    "boba_shop_count",
    "boba_shops_per_10k",
    "age_15_29",
    "asian_population",
    "age_15_29_norm",
    "asian_population_norm",
    "boba_shops_per_10k_norm",
    "underserved_score",
    "cluster"
]

final_df = analysis_df[final_columns].copy()

final_df.to_csv(
    "data/processed/boba_analysis_ml.csv",
    index=False
)

print("Final ML dataset saved to data/processed/boba_analysis_ml.csv")