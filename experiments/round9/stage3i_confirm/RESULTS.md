# IIIi independent confirmation

| Pressure | Arm | Alive | Mean life | Reserve burden | Wrong exposure | Recurrence min E | Recurrence net | Interruptions |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 0.0 | mapping | 20/20 | 12000.0 | 0.00000000 | 0.252979 | 1.522657 | 0.00349753 | 0 |
| 0.0 | reset | 20/20 | 12000.0 | 0.00000000 | 0.593729 | 1.328138 | 0.00311954 | 0 |
| 0.0 | bank | 20/20 | 12000.0 | 0.00000000 | 0.276313 | 1.482934 | 0.00339666 | 0 |
| 0.0 | reset_interrupt | 20/20 | 12000.0 | 0.00000000 | 0.593729 | 1.328138 | 0.00311954 | 0 |
| 0.0 | bank_interrupt | 20/20 | 12000.0 | 0.00000000 | 0.276313 | 1.482934 | 0.00339666 | 0 |
| 0.004 | mapping | 20/20 | 12000.0 | 0.00233591 | 0.262979 | 1.147582 | 0.00216000 | 4 |
| 0.004 | reset | 19/20 | 11506.6 | 0.03426121 | 0.614208 | 0.893520 | 0.00179063 | 0 |
| 0.004 | bank | 19/20 | 11506.6 | 0.02742530 | 0.310479 | 1.070185 | 0.00206794 | 0 |
| 0.004 | reset_interrupt | 19/20 | 11506.6 | 0.03416029 | 0.609854 | 0.893383 | 0.00174833 | 10 |
| 0.004 | bank_interrupt | 19/20 | 11506.6 | 0.02712683 | 0.301729 | 1.094370 | 0.00210924 | 10 |

200 lives, 2,360,532 ticks; 7791 decision records. All trace SHA256, physical ledgers, cue histories and decision replay passed.

Mapping feasibility: PASS
Gate: PASS

## Additional metrics

0.0 mapping: phase late nets [0.0003366800752139091, 0.006621434776563478, 0.0003318438427547192, 0.006620962532543422, 0.00033559051804522437, 0.006654470862309789]; recurrence acquisition net 0.00346711.
0.0 reset: phase late nets [0.0004687749823266924, 0.0065930761623439514, 0.00040871287812552383, 0.006649587869018548, 0.0002926764987222088, 0.006589202873222534]; recurrence acquisition net 0.00306296.
0.0 bank: phase late nets [0.0004687749823266924, 0.0065930761623439514, 0.0003327707033963311, 0.006626336749309708, 0.00033588062352204063, 0.006622366741943007]; recurrence acquisition net 0.00349362.
0.0 bank vs reset: paired burden wins 0/20, wrong-exposure wins 20/20.
0.0 reset_interrupt: phase late nets [0.0004687749823266924, 0.0065930761623439514, 0.00040871287812552383, 0.006649587869018548, 0.0002926764987222088, 0.006589202873222534]; recurrence acquisition net 0.00306296.
0.0 bank_interrupt: phase late nets [0.0004687749823266924, 0.0065930761623439514, 0.0003327707033963311, 0.006626336749309708, 0.00033588062352204063, 0.006622366741943007]; recurrence acquisition net 0.00349362.
0.0 bank_interrupt vs reset_interrupt: paired burden wins 0/20, wrong-exposure wins 20/20.
0.004 mapping: phase late nets [0.0003366800752139091, 0.006615814684480277, 0.00033192270497802605, 0.006621432395500698, 0.00033538567573240124, 0.006635588300554804]; recurrence acquisition net 0.00210696.
0.004 reset: phase late nets [0.0004687749823266924, 0.00659552151348272, 0.0004125560021066466, 0.006674925200575838, 0.0002906059802892152, 0.006576484657465311]; recurrence acquisition net 0.00174350.
0.004 bank: phase late nets [0.0004687749823266924, 0.00659552151348272, 0.00033314801599887406, 0.006616363054513481, 0.0003376583383216023, 0.0066263041923624935]; recurrence acquisition net 0.00216595.
0.004 bank vs reset: paired burden wins 17/20, wrong-exposure wins 19/20.
0.004 reset_interrupt: phase late nets [0.0004687749823266924, 0.006579760214115797, 0.00037729096022351866, 0.0066642629773404835, 0.00029313619288591855, 0.006589207790782124]; recurrence acquisition net 0.00172216.
0.004 bank_interrupt: phase late nets [0.0004687749823266924, 0.006579760214115797, 0.0003335638946556664, 0.00664086393853245, 0.0003370074243385442, 0.006584013269358217]; recurrence acquisition net 0.00209728.
0.004 bank_interrupt vs reset_interrupt: paired burden wins 16/20, wrong-exposure wins 19/20.

Reserve burden averages max(0,.5-E_next) over first600 ticks of four recurrences, with absorbing zero after death. Wrong option exposure likewise absorbing wrong. Phase means and recurrence net omit incomplete windows; not a survivor-unbiased return comparison. All supplied context thresholds and schedule options remain engineered. Held-out seed confirmation within same world family; no proof of indefinite survival.
