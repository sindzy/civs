# Prototype slice: 1700 CE

Polygons active: 104. Coded in Seshat at 1700: 34 (79 % of polygon area). Seshat ID but dates don't contain 1700: 0. Seshat ID with no data: 14. No Seshat ID: 56.

Territory filled from Cliopatria area: at_habsburg_2, et_funj_sultanate, in_madurai_nayaks, in_thanjavur_maratha_k, it_venetian_rep_4, nl_dutch_emp_1, pt_portuguese_emp_2, ru_crimean_khanate, th_ayutthaya, ye_qasimid_dyn.

Check against Equinox-2020 SPC (8-CC scale) at 1700, matched by home NGA: n = 23, Pearson r = 0.988.

| polity_id                       | nga                        |   ours |   equinox |
|:--------------------------------|:---------------------------|-------:|----------:|
| cn_qing_dyn_1                   | Middle Yellow River Valley |  4.082 |     8.183 |
| ec_shuar_1                      | Lowland Andes              | -4.531 |     2.974 |
| es_spanish_emp_1                | Cuzco                      |  4.082 |     7.878 |
| fr_bourbon_k_2                  | Paris Basin                |  4.016 |     7.867 |
| gb_british_emp_1                | Deccan                     |  4.073 |     7.368 |
| gh_akan                         | Ghanaian Coast             | -2.018 |     4.736 |
| id_iban_1                       | Kapuasi Basin              | -4.561 |     2.786 |
| id_mataram_k                    | Central Java               |  1.229 |     5.874 |
| in_mughal_emp                   | Kachi Plain                |  3.281 |     7.531 |
| ir_safavid_emp                  | Susiana                    |  2.98  |     7.22  |
| it_papal_state_4                | Latium                     |  2.522 |     6.835 |
| it_venetian_rep_4               | Crete                      |  2.899 |     7.853 |
| jp_tokugawa_shogunate           | Kansai                     |  3.452 |     7.597 |
| ml_segou_k                      | Niger Inland Delta         | -1.595 |     4.674 |
| mn_zungharian_emp               | Orkhon Valley              |  1.108 |     6.004 |
| ru_sakha_late                   | Lena River Valley          | -3.236 |     4.269 |
| th_ayutthaya                    | Cambodian Basin            |  2.39  |     6.636 |
| tr_ottoman_emp_3                | Konya Plain                |  4.023 |     7.903 |
| us_early_illinois_confederation | Cahokia                    | -2.821 |     3.978 |
| us_haudenosaunee_1              | Finger Lakes               | -2.999 |     4.145 |
| us_hawaii_3                     | Big Island Hawaii          | -2.561 |     4.224 |
| uz_janid_dyn                    | Sogdiana                   |  2.075 |     6.636 |
| ye_qasimid_dyn                  | Yemeni Coastal Plain       |  0.706 |     5.833 |

## Coded polities, by SPC1

| Name                      | seshat_id              |   SPC1 |
|:--------------------------|:-----------------------|-------:|
| Habsburg Monarchy         | at_habsburg_2          |   4.14 |
| Qing Dynasty              | cn_qing_dyn_1          |   4.08 |
| Spanish Empire            | es_spanish_emp_1       |   4.08 |
| Dutch East India Company  | nl_dutch_emp_1         |   4.03 |
| Ottoman Empire            | tr_ottoman_emp_3       |   4.02 |
| Kingdom of France         | fr_bourbon_k_2         |   4.02 |
| Tokugawa Shogunate        | jp_tokugawa_shogunate  |   3.45 |
| Mughal Empire             | in_mughal_emp          |   3.28 |
| Portuguese Empire         | pt_portuguese_emp_2    |   3.08 |
| Safavid Dynasty           | ir_safavid_emp         |   2.98 |
| Republic of Venice        | it_venetian_rep_4      |   2.9  |
| Tsardom of Russia         | ru_romanov_dyn_1       |   2.9  |
| Bornu Empire              | ni_bornu_emp           |   2.65 |
| Funj Sultanate            | et_funj_sultanate      |   2.54 |
| Papal States              | it_papal_state_4       |   2.52 |
| Ayutthaya Kingdom         | th_ayutthaya           |   2.39 |
| Khanate of Bukhara        | uz_janid_dyn           |   2.07 |
| Thanjavur Maratha Kingdom | in_thanjavur_maratha_k |   1.84 |
| Crimean Khanate           | ru_crimean_khanate     |   1.84 |
| Oyo Empire                | ni_oyo_emp_2           |   1.8  |
| Nayaks of Madurai         | in_madurai_nayaks      |   1.25 |
| Mataram Sultanate         | id_mataram_k           |   1.23 |
| Dzungar Khanate           | mn_zungharian_emp      |   1.11 |
| Qasimids                  | ye_qasimid_dyn         |   0.71 |
| Haudenosaunee             | us_haudenosaunee_1     |  -3    |

## Polaris rows logged as suspect (value_to < value_from, or territory above all land); impossible territories dropped

| polity_id                       | variable_name                        |   value_from |         value_to |   year_from |
|:--------------------------------|:-------------------------------------|-------------:|-----------------:|------------:|
| af_durrani_emp                  | polity_territory                     |      1790000 | 490000           |        1800 |
| cn_northern_song_dyn            | polity_territory                     |      3033000 |      2.9e+06     |        1000 |
| cn_northern_song_dyn            | polity_territory                     |      2367000 |      2.233e+06   |        1100 |
| cn_yuan_dyn                     | polity_territory                     |     24000000 |      1.1e+07     |        1300 |
| ir_seleucid_emp                 | polity_territory                     |      2300000 | 475000           |        -200 |
| at_habsburg_2                   | polity_territory                     |    673396908 |      6.73397e+08 |        1790 |
| us_early_illinois_confederation | polity_population                    |          600 |    300           |        1800 |
| tr_east_roman_emp               | polity_population                    |     15000000 |      1.25e+07    |         600 |
| tr_east_roman_emp               | population_of_the_largest_settlement |       250000 | 150000           |         600 |
