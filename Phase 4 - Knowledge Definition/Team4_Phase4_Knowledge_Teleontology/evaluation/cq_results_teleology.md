# CQ check on the aligned datasets (teleology vocabulary)
Aligned CSVs loaded as RDF (`alignment_check_instances.ttl`) + teleology + OWL 2 RL closure. Phase 2 row counts (ontology v0.8, same data) are given for comparison.

## CQ1: Which tourist attractions are located in Khuvsgul aimag, and in which soums?

Rows: 1 (Phase 2: 1)
| attraction | type | soum |
|---|---|---|
| Khuvsgul Lake | Lake_GID-49734 | Khankh |

## CQ2: Which ger camps and resorts are located near Khuvsgul Lake?

Rows: 5 (Phase 2: 5)
| accommodation | class | capacity | season |
|---|---|---|---|
| Toilogt Eco Ger Camp | TouristCamp_GID-15862 | 120 | 05-10 |
| Nature's Door Camp | Resort_GID-46480 | 90 | 06-09 |
| Ashihai Resort | Resort_GID-46480 | 80 | 01-12 |
| Khuvsgul Eco Tour Camp | TouristCamp_GID-15862 | 75 | 06-10 |
| Blue Pearl Ger Camp | TouristCamp_GID-15862 | 60 | 05-09 |

## CQ3: Which tour routes start in Ulaanbaatar, how many days do they take and which attractions do they visit, in order?

Rows: 21 (Phase 2: 21)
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

... 9 more rows

## CQ4: Which restaurants, accommodations and fuel stations are near Terkhiin Tsagaan Lake, and what are their opening hours?

Rows: 5 (Phase 2: 5)
| name | class | hours |
|---|---|---|
| Maya Ger Camp | TouristCamp_GID-15862 |  |
| White Lake Tour Camp | TouristCamp_GID-15862 |  |
| Arkhangai Paradise Camp | TouristCamp_GID-15862 |  |
| Khorgo Crater Lodge | Lodge_GID-20193 |  |
| Terkhiin Tsagaan Nuur Camp | TouristCamp_GID-15862 |  |

## CQ5: Which other accommodations in the same soum as my camp (Toilogt) offer horse riding, and what is their capacity?

Rows: 2 (Phase 2: 2)
| other | soum | capacity |
|---|---|---|
| Nature's Door Camp | Alag-Erdene | 90 |
| Blue Pearl Ger Camp | Alag-Erdene | 60 |

## CQ6: How many lakes, mountains and rivers are recorded in each aimag?

Rows: 15 (Phase 2: 15)
| aimag | class | n |
|---|---|---|
| Bayan-Ulgii | Lake_GID-49734 | 1 |
| Bayankhongor | MountainRange_GID-50124 | 1 |
| Bulgan | River_GID-50163 | 2 |
| Dornod | Lake_GID-49734 | 2 |
| Dundgovi | Desert_GID-45875 | 1 |
| Govi-Altai | MountainRange_GID-50124 | 1 |
| Govisumber | Plateau_GID-50371 | 1 |
| Khentii | River_GID-50163 | 2 |
| Khovd | Lake_GID-49734 | 2 |
| Khuvsgul | Lake_GID-49734 | 3 |
| Khuvsgul | River_GID-50163 | 1 |
| Tuv | MountainRange_GID-50124 | 1 |

... 3 more rows

## CQ7: Which activities can be done at Khuvsgul Lake in summer, who offers them and at what price?

Rows: 9 (Phase 2: 9)
| activity | provider | price | currency |
|---|---|---|---|
| Boating / Kayaking | Blue Pearl Ger Camp | 12.0 | Dollar_GID-72443 |
| Boating / Kayaking | Nature's Door Camp |  |  |
| Boating / Kayaking | Toilogt Eco Ger Camp |  |  |
| Fishing | Blue Pearl Ger Camp | 0.0 | Dollar_GID-72443 |
| Hiking | Blue Pearl Ger Camp | 0.0 | Dollar_GID-72443 |
| Hiking | Nature's Door Camp |  |  |
| Horse Riding | Blue Pearl Ger Camp | 8.0 | Dollar_GID-72443 |
| Horse Riding | Nature's Door Camp |  |  |
| Horse Riding | Toilogt Eco Ger Camp |  |  |

## CQ8: Which aimag has the largest number of accommodations and service points per tourist attraction?

Rows: 7 (Phase 2: 7)
| aimag | accommodations | services | attractions |
|---|---|---|---|
| Umnugovi | 14 | 0 | 3 |
| Tuv | 10 | 0 | 1 |
| Dundgovi | 6 | 0 | 3 |
| Arkhangai | 6 | 0 | 2 |
| Khuvsgul | 5 | 0 | 1 |
| Bayan-Ulgii | 5 | 0 | 1 |
| Uvurkhangai | 4 | 0 | 3 |

## CQ9: Which ger camps and resorts near Khuvsgul Lake are still open in September, and how many guests can they host?

Rows: 5 (Phase 2: new CQ)
| accommodation | season | capacity |
|---|---|---|
| Toilogt Eco Ger Camp | 05-10 | 120 |
| Nature's Door Camp | 06-09 | 90 |
| Ashihai Resort | 01-12 | 80 |
| Khuvsgul Eco Tour Camp | 06-10 | 75 |
| Blue Pearl Ger Camp | 05-09 | 60 |

## CQ10: Which accommodations are open in winter, and which activities do they offer?

Rows: 5 (Phase 2: new CQ)
| accommodation | season | activity |
|---|---|---|
| Ashihai Resort | 01-12 |  |
| Hustai Ger Camp | 01-12 |  |
| Red Rock Resort | 01-12 |  |
| Terelj Hotel & Spa | 01-12 |  |
| Tsenkher Hot Spring Resort | 01-12 |  |

## CQ11: For each activity offered at Khuvsgul Lake, what are the lowest and the highest prices, and in which currency?

Rows: 4 (Phase 2: new CQ)
| activity | currency | lowest | highest | offers |
|---|---|---|---|---|
| Boating / Kayaking | Dollar_GID-72443 | 12.0 | 12.0 | 1 |
| Fishing | Dollar_GID-72443 | 0.0 | 0.0 | 1 |
| Hiking | Dollar_GID-72443 | 0.0 | 0.0 | 1 |
| Horse Riding | Dollar_GID-72443 | 8.0 | 8.0 | 1 |

## CQ12: Which activity offers in summer cost less than 10 USD, how long do they take and who offers them?

Rows: 3 (Phase 2: new CQ)
| activity | provider | price | hours |
|---|---|---|---|
| Fishing | Blue Pearl Ger Camp | 0.0 |  |
| Hiking | Blue Pearl Ger Camp | 0.0 |  |
| Horse Riding | Blue Pearl Ger Camp | 8.0 | 1.0 |

## CQ13: Which restaurants and fuel stations in the soum of Terkhiin Tsagaan Lake are open after 20:00?

Rows: 0 (Phase 2: new CQ)

## CQ14: Which soums with a tourist attraction have no fuel station and no medical point?

Rows: 15 (Phase 2: new CQ)
| soum | attractions |
|---|---|
| Altanbulag | 1 |
| Baruunburen | 1 |
| Bat-Ulzii | 2 |
| Bulgan | 1 |
| Delgertsogt | 1 |
| Khankh | 1 |
| Khankhongor | 1 |
| Kharkhorin | 1 |
| Khutag-Undor | 1 |
| Saikhan-Ovoo | 1 |
| Sevrei | 1 |
| Tariat | 1 |

... 3 more rows
