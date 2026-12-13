# Competency-question queries and results


## CQ1: Which tourist attractions are located in Khuvsgul aimag, and in which soums?

Expected: Khuvsgul Lake, located in a soum of Khuvsgul aimag (MN-041)

Actual rows: 1

| attraction | type | soum |
|---|---|---|
| Khuvsgul Lake | Lake | Khankh |

## CQ2: Which ger camps and resorts are located near Khuvsgul Lake?

Expected: The 5 camps the team listed at the lake (Toilogt, Nature's Door, Ashihai, Blue Pearl, Khuvsgul Eco Tour)

Actual rows: 5

| accommodation | type | capacity | season |
|---|---|---|---|
| Toilogt Eco Ger Camp | Tourist Camp | 120 | 05-10 |
| Nature's Door Camp | Resort | 90 | 06-09 |
| Ashihai Resort | Resort | 80 | 01-12 |
| Khuvsgul Eco Tour Camp | Tourist Camp | 75 | 06-10 |
| Blue Pearl Ger Camp | Tourist Camp | 60 | 05-09 |

## CQ3: Which tour routes start in Ulaanbaatar, how many days do they take and which attractions do they visit, in order?

Expected: TR-01 (20 days, 16 stops from Amarbayasgalant to Terelj) and TR-02 (10 days, 5 stops from Terelj to Erdene Zuu)

Actual rows: 21

| route | days | order | day | attraction |
|---|---|---|---|---|
| Active Tour in Central Mongolia - 10 Days | 10 | 1 | 3 | Terelj Valley & Granite Rocks |
| Active Tour in Central Mongolia - 10 Days | 10 | 2 | 4 | Hustai Mountains |
| Active Tour in Central Mongolia - 10 Days | 10 | 3 | 6 | Orkhon Valley & Waterfall |
| Active Tour in Central Mongolia - 10 Days | 10 | 4 | 7 | Tovkhon Monastery |
| Active Tour in Central Mongolia - 10 Days | 10 | 5 | 8 | Erdene Zuu Monastery |
| Mongolia's natural splendors: a 20-day tour | 20 | 1 | 2 | Amarbayasgalant Monastery |
| Mongolia's natural splendors: a 20-day tour | 20 | 2 | 3 | Uran Togoo Volcano |
| Mongolia's natural splendors: a 20-day tour | 20 | 3 | 4 | Khuvsgul Lake |
| Mongolia's natural splendors: a 20-day tour | 20 | 4 | 5 | Khuvsgul Lake |
| Mongolia's natural splendors: a 20-day tour | 20 | 5 | 7 | Khorgo-Terkhiin Tsagaan Nuur |
| Mongolia's natural splendors: a 20-day tour | 20 | 6 | 8 | Tsenkher Hot Spring |
| Mongolia's natural splendors: a 20-day tour | 20 | 7 | 9 | Orkhon Valley & Waterfall |
| Mongolia's natural splendors: a 20-day tour | 20 | 8 | 10 | Tovkhon Monastery |
| Mongolia's natural splendors: a 20-day tour | 20 | 9 | 11 | Ongi Monastery |
| Mongolia's natural splendors: a 20-day tour | 20 | 10 | 12 | Bayanzag (Flaming Cliffs) |

... 6 more rows

## CQ4: Which restaurants, accommodations and fuel stations are near Terkhiin Tsagaan Lake?

Expected: Camps at the lake (5) plus restaurants and fuel stations in the area

Actual rows: 5

| name | kind |
|---|---|
| Terkhiin Tsagaan Nuur Camp | Tourist Camp |
| Khorgo Crater Lodge | Lodge |
| Maya Ger Camp | Tourist Camp |
| White Lake Tour Camp | Tourist Camp |
| Arkhangai Paradise Camp | Tourist Camp |

## CQ5: Which other accommodations in the same soum as Toilogt camp offer horse riding, and what is their capacity?

Expected: Nature's Door Camp (90) and Blue Pearl Ger Camp (60), both in Alag-Erdene soum

Actual rows: 2

| other | soum | capacity |
|---|---|---|
| Nature's Door Camp | Alag-Erdene | 90 |
| Blue Pearl Ger Camp | Alag-Erdene | 60 |

## CQ6: How many lakes, mountains and rivers are recorded in each aimag?

Expected: A count per aimag and feature type (e.g. Uvs: 4 lakes)

Actual rows: 15

| aimag | featureType | n |
|---|---|---|
| Bayan-Ulgii | Lake | 1 |
| Bayankhongor | Mountain Range | 1 |
| Bulgan | River | 2 |
| Dornod | Lake | 2 |
| Dundgovi | Desert | 1 |
| Govi-Altai | Mountain Range | 1 |
| Govisumber | Plateau | 1 |
| Khentii | River | 2 |
| Khovd | Lake | 2 |
| Khuvsgul | Lake | 3 |
| Khuvsgul | River | 1 |
| Tuv | Mountain Range | 1 |
| Uvs | Lake | 4 |
| Zavkhan | Lake | 1 |
| Zavkhan | River | 1 |

## CQ7: Which activities can be done at Khuvsgul Lake in summer, who offers them and at what price?

Expected: Horse riding (Blue Pearl 8 USD/h; Toilogt; Nature's Door), boating/kayaking (Blue Pearl 12 USD; Toilogt; Nature's Door), fishing and hiking

Actual rows: 9

| activity | provider | price | currency |
|---|---|---|---|
| Boating / Kayaking | Blue Pearl Ger Camp | 12.0 | USD |
| Boating / Kayaking | Nature's Door Camp |  |  |
| Boating / Kayaking | Toilogt Eco Ger Camp |  |  |
| Fishing | Blue Pearl Ger Camp | 0.0 | USD |
| Hiking | Blue Pearl Ger Camp | 0.0 | USD |
| Hiking | Nature's Door Camp |  |  |
| Horse Riding | Blue Pearl Ger Camp | 8.0 | USD |
| Horse Riding | Nature's Door Camp |  |  |
| Horse Riding | Toilogt Eco Ger Camp |  |  |

## CQ8: Which aimag has the largest number of accommodations and service points per tourist attraction?

Expected: Umnugovi has the most accommodations (14); a ratio per attraction for each aimag

Actual rows: 7

| aimag | accommodations | services | attractions |
|---|---|---|---|
| Umnugovi | 14 | 0 | 3 |
| Tuv | 10 | 0 | 1 |
| Dundgovi | 6 | 0 | 3 |
| Arkhangai | 6 | 0 | 2 |
| Bayan-Ulgii | 5 | 0 | 1 |
| Khuvsgul | 5 | 0 | 1 |
| Uvurkhangai | 4 | 0 | 3 |