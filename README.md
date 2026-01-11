# Bubble Tea Expansion Analysis in Toronto

## Overview
This project analyzes the spatial distribution of bubble tea shops across Toronto neighbourhoods and compares existing supply with neighbourhood-level demographic demand indicators. The goal is to identify potentially underserved neighbourhoods that may represent opportunities for future retail expansion.

The project combines:
- Toronto census-based neighbourhood demographics
- Bubble tea store locations extracted from OpenStreetMap
- Geographic neighbourhood boundaries
- Python-based spatial analysis and feature engineering
- Unsupervised machine learning for ranking and segmentation

The final output is an interactive Tableau dashboard built on a machine-learning–enhanced analytical dataset.

### Interactive Tableau Dashboard 
The results of this analysis are visualized in an interactive Tableau dashboard, which can be viewed here:
https://public.tableau.com/app/profile/frank.xu4815/viz/bobaanalysisvisualization/BubbleTeaExpansionAnalysisDashboard

The dashboard presents an underserved neighbourhood heat map, ranked expansion opportunities, and cluster market archetypes to support intuitive, data-driven interpretation in determining where future bubble tea retail expansion is most viable.


---

## Data Sources

### 1. Neighbourhood Demographics
**Source:** City of Toronto Open Data Portal  
**Dataset:** Neighbourhood Profiles  
https://open.toronto.ca/dataset/neighbourhood-profiles/

Provides census-based demographic information at the neighbourhood level, including population counts, age distributions, and visible minority breakdowns.

---

### 2. Bubble Tea Store Locations
**Source:** OpenStreetMap via Overpass API  
**Tool:** Overpass Turbo  
https://overpass-turbo.eu/

Bubble tea locations were queried from OpenStreetMap using a combination of:
- Explicit bubble tea tags (where available)
- Tea / beverage shop classifications
- A curated list of major bubble tea franchise names

**Data limitations:**  
Business tagging on OpenStreetMap is not fully standardized, particularly for smaller independent stores. As a result, the dataset prioritizes high-confidence locations (explicit tags and known franchises) rather than complete coverage.

The extracted data was exported as GeoJSON.

---

### 3. Neighbourhood Boundaries
**Source:** City of Toronto Open Data Portal  
**Dataset:** Neighbourhood Boundaries  
https://open.toronto.ca/dataset/neighbourhoods/

Official neighbourhood polygon boundaries used for spatial assignment of bubble tea locations.

---

## Methodology

### 1. Data Loading and Preparation
- Demographic data loaded from Excel using `pandas`
- Bubble tea locations and neighbourhood boundaries loaded as GeoDataFrames using `geopandas`
- Demographic tables were transposed so that each row represents a neighbourhood

---

### 2. Spatial Analysis
- A point-in-polygon spatial join was performed to assign each bubble tea shop to a Toronto neighbourhood
- Bubble tea shops were aggregated to compute the total number of shops per neighbourhood
- Neighbourhood naming inconsistencies were cleaned to enable reliable merging across datasets

---

### 3. Feature Engineering
Selected demographic variables were engineered to act as demand proxies:
- Total population
- Youth / young adult population (ages 15–29), aggregated from multiple age bins
- Median age
- Asian population, aggregated from multiple visible minority categories

These features were selected to balance interpretability with relevance to bubble tea consumption patterns.

---

### 4. Supply–Demand Integration
- Neighbourhood-level bubble tea counts were merged with demographic features
- Neighbourhoods with no identified bubble tea shops were retained and assigned a count of zero
- Bubble tea availability was normalized as shops per 10,000 residents to allow fair comparison across neighbourhoods of different sizes

---

## Machine Learning Analysis

This project applies unsupervised machine learning to identify neighbourhoods with high potential demand but relatively low existing supply.

### Feature Scaling
Demand and supply features were scaled to a 0–1 range using min–max normalization to ensure comparability across variables and suitability for machine learning algorithms.

---

### Composite “Underserved Score” Model
A transparent, linear composite scoring model was constructed to rank neighbourhoods by expansion potential. The score combines:
- Youth demand (40%)
- Cultural demand (Asian population, 40%)
- Existing supply penalty (−20%)

Higher scores indicate neighbourhoods that are relatively underserved given their demographic characteristics. This approach mirrors decision-support models commonly used in retail site selection and urban analytics.

---

### K-Means Clustering
K-means clustering was applied to the normalized demand and supply features to segment neighbourhoods into distinct market archetypes. The clustering analysis provides structural insight into patterns across Toronto by grouping neighbourhoods with similar demographic and supply characteristics.

Cluster labels are used for interpretation and visualization and do not represent rankings.

---

### Cluster Summary (Mean Values by Cluster)

| Cluster | Avg Age 15–29 | Avg Asian Population | Avg Boba Shops / 10k | Avg Underserved Score |
|--------:|--------------:|---------------------:|---------------------:|----------------------:|
| 0 | 2,446.89 | 2,432.74 | 0.14 | 0.09 |
| 1 | 7,284.58 | 14,122.92 | 0.35 | **0.52** |
| 2 | 4,288.07 | 7,673.64 | 0.16 | 0.27 |
| 3 | 4,209.75 | 3,351.00 | **2.10** | 0.10 |

---

### Cluster Interpretation

**Cluster 1 — High Demand / Low Supply**  
Neighbourhoods with the highest youth population and largest Asian populations, but relatively low bubble tea density. These areas have the highest underserved scores, indicating strong unmet demand and representing the strongest candidates for future expansion.

**Cluster 2 — Moderate Demand / Low Supply**  
Neighbourhoods with moderate youth and Asian populations and low existing supply. These areas show moderate underserved scores and may represent secondary expansion opportunities depending on strategic priorities.

**Cluster 0 — Low Demand / Low Supply**  
Neighbourhoods with comparatively low demographic demand and low bubble tea density. Despite limited supply, the underlying market size appears constrained, resulting in lower underserved scores.

**Cluster 3 — Saturated Markets**  
Neighbourhoods with very high bubble tea density relative to demographic demand. These areas exhibit low underserved scores and are likely saturated, making them less suitable for additional retail expansion.

This clustering complements the underserved score by providing contextual segmentation, enabling more nuanced interpretation of expansion opportunities across Toronto.

---

## Output
The final machine-learning–enhanced dataset includes:
- One row per Toronto neighbourhood
- Demographic demand indicators
- Bubble tea supply counts and density
- Underserved score
- K-means cluster assignment

---

## Tools & Technologies
- Python
- pandas
- geopandas
- scikit-learn
- OpenStreetMap & Overpass API
- Tableau