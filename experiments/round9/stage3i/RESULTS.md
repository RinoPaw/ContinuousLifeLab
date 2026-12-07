# IIIi: physiological pressure and policy recall

| Pressure | Arm | Alive | Mean life | Reserve burden | Wrong exposure | Recurrence min E | Recurrence net | Interruptions |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 0.0 | mapping | 6/6 | 12000.0 | 0.00000000 | 0.195069 | 1.591568 | 0.00352521 | 0 |
| 0.0 | reset | 6/6 | 12000.0 | 0.00000000 | 0.624236 | 1.315584 | 0.00299158 | 0 |
| 0.0 | bank | 6/6 | 12000.0 | 0.00000000 | 0.383958 | 1.421329 | 0.00335709 | 0 |
| 0.0 | reset_interrupt | 6/6 | 12000.0 | 0.00000000 | 0.624236 | 1.315584 | 0.00299158 | 0 |
| 0.0 | bank_interrupt | 6/6 | 12000.0 | 0.00000000 | 0.383958 | 1.421329 | 0.00335709 | 0 |
| 0.004 | mapping | 6/6 | 12000.0 | 0.00102194 | 0.195069 | 1.240019 | 0.00219188 | 0 |
| 0.004 | reset | 4/6 | 10829.7 | 0.07588204 | 0.687986 | 0.852629 | 0.00164146 | 0 |
| 0.004 | bank | 6/6 | 12000.0 | 0.00406039 | 0.383958 | 1.054490 | 0.00202375 | 0 |
| 0.004 | reset_interrupt | 4/6 | 10829.7 | 0.07652393 | 0.676389 | 0.843137 | 0.00166245 | 4 |
| 0.004 | bank_interrupt | 6/6 | 12000.0 | 0.00231844 | 0.349236 | 1.108678 | 0.00212331 | 2 |

60 lives, 705,956 ticks; 2356 decision records. All trace SHA256, physical ledgers, cue histories and decision replay passed.

Gate: PASS

## Additional metrics

0.0 mapping: phase late nets [0.00034176244372227595, 0.006606445480182683, 0.00032934053906864667, 0.006629973584226839, 0.0003253336490964321, 0.00656748143308412]; recurrence acquisition net 0.00365360.
0.0 reset: phase late nets [0.0004295591945135001, 0.006688209905038022, 0.0003585553694211458, 0.006653693286516879, 0.00035067220217399657, 0.00661046500220963]; recurrence acquisition net 0.00300493.
0.0 bank: phase late nets [0.0004295591945135001, 0.006688209905038022, 0.0003325771927922988, 0.006666997324655313, 0.00032957799586869145, 0.00668967040648225]; recurrence acquisition net 0.00334344.
0.0 bank vs reset: paired burden wins 0/6, wrong-exposure wins 6/6.
0.0 reset_interrupt: phase late nets [0.0004295591945135001, 0.006688209905038022, 0.0003585553694211458, 0.006653693286516879, 0.00035067220217399657, 0.00661046500220963]; recurrence acquisition net 0.00300493.
0.0 bank_interrupt: phase late nets [0.0004295591945135001, 0.006688209905038022, 0.0003325771927922988, 0.006666997324655313, 0.00032957799586869145, 0.00668967040648225]; recurrence acquisition net 0.00334344.
0.0 bank_interrupt vs reset_interrupt: paired burden wins 0/6, wrong-exposure wins 6/6.
0.004 mapping: phase late nets [0.00034176244372227595, 0.006606445480182683, 0.00032934053906864667, 0.006629973584226839, 0.0003253336490964321, 0.00656748143308412]; recurrence acquisition net 0.00232026.
0.004 reset: phase late nets [0.0004295591945135001, 0.006688209905038022, 0.0003585553694211458, 0.00666788206475344, 0.00039954083192429355, 0.00666181144675932]; recurrence acquisition net 0.00172385.
0.004 bank: phase late nets [0.0004295591945135001, 0.006688209905038022, 0.0003325771927922988, 0.006666997324655313, 0.00032957799586869145, 0.00668967040648225]; recurrence acquisition net 0.00201011.
0.004 bank vs reset: paired burden wins 5/6, wrong-exposure wins 6/6.
0.004 reset_interrupt: phase late nets [0.0004295591945135001, 0.006606750420054358, 0.0003331693177415641, 0.006600146918484319, 0.0003464575110579123, 0.006664075571011752]; recurrence acquisition net 0.00168512.
0.004 bank_interrupt: phase late nets [0.0004295591945135001, 0.006606750420054358, 0.00033257539601981497, 0.006675658985816815, 0.00032957627750079013, 0.006597486592511578]; recurrence acquisition net 0.00203908.
0.004 bank_interrupt vs reset_interrupt: paired burden wins 6/6, wrong-exposure wins 6/6.

Reserve burden averages max(0,.5-E_next) over first600 ticks of four recurrences, with absorbing zero after death. Wrong option exposure likewise absorbing wrong. Phase means and recurrence net omit incomplete windows; not a survivor-unbiased return comparison. All supplied context thresholds and schedule options remain engineered. No independent confirmation or proof of indefinite survival.
