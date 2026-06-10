# Printer Power Notes

These presets are local, editable estimates for average runtime draw while printing. They are not peak or warmup limits. Peak warmup can be much higher, especially on large heated beds, enclosed printers, and high-temperature machines.

Actual draw changes with material, bed temperature, chamber temperature, room temperature, part-cooling fans, bed area used, toolhead count, and print length.

Last reviewed: 2026-06-10.

## Source Links

### Bambu Lab

- Bambu Lab official power-parameter wiki: https://wiki.bambulab.com/en/general/power-consumption
- Bambu Lab A1 mini official specs: https://bambulab.com/en/a1-mini/tech-specs
- 3D Print Beginner A1 mini review with measured power draw: https://3dprintbeginner.com/bambu-lab-a1-mini-and-ams-lite-review/
- Call3D Bambu Lab power-consumption guide: https://www.call-3d.com/blogs/upgrades/bambu-lab-power-consumption-review
- Bambu Lab forum, A1 power consumption: https://forum.bambulab.com/t/power-consumption-for-a1-printer/92095
- Bambu Lab forum, X1-series power consumption: https://forum.bambulab.com/t/power-consumption-data/4180
- Bambu Lab forum, P1S power consumption: https://forum.bambulab.com/t/p1s-power-consumption/173002
- Bambu Lab forum, H2D preheat/power discussion: https://forum.bambulab.com/t/h2d-preheat-power-limits/172272
- Reddit community P1S measurement discussion: https://www.reddit.com/r/BambuLab/comments/1b3p835/for_those_wondering_about_their_p1s_power_usage/
- Reddit community H2D measurement discussion: https://www.reddit.com/r/BambuLab/comments/1ptwu1k/real_power_consumption_of_the_h2d_measured_over/

### Prusa

- Current Prusa 3D printer lineup: https://www.prusa3d.com/category/3d-printers/
- Prusa CORE One+ official specs, including 90 W PLA / 110 W ABS runtime draw: https://www.prusa3d.com/product/prusa-core-one/
- Prusa CORE One reseller specs with 90 W PLA / 110 W ABS runtime draw: https://www.3djake.com/prusa/core-one
- Prusa CORE One L official specs, including 90 W PLA / 155 W PETG / 215 W ASA runtime draw and 630 W preheating: https://www.prusa3d.com/product/prusa-core-one-l-2/
- Original Prusa MK4S official specs, including 80 W PLA / 120 W ABS runtime draw: https://www.prusa3d.com/product/original-prusa-mk4s-3d-printer/
- Prusa Knowledge Base FAQ for MK-series 80 W PLA / 120 W ABS: https://help.prusa3d.com/article/faq-frequently-asked-questions_1932
- Prusa forum MK4/MK3S+ measurements around 80-140 W while running: https://forum.prusa3d.com/forum/english-forum-original-prusa-i3-mk4-general-discussion-announcements-and-releases/power-consumption-2/
- Prusa MINI+ product context: https://www.prusa3d.com/product/original-prusa-mini-semi-assembled-3d-printer-enclosure-bundle-5/
- Prusa forum MINI+ measurements and discussion: https://forum.prusa3d.com/forum/general-discussion-announcements-and-releases/prusa-mini-power-usage/
- Original Prusa XL product context: https://www.prusa3d.com/product/original-prusa-xl-single-toolhead-3d-printer/
- Prusa forum XL power draw discussion: https://forum.prusa3d.com/forum/original-prusa-xl-tool-changer-general-discussion-announcements-and-releases/does-anyone-know-the-max-power-draw-of-a-5-tool-xl/
- Original Prusa SL1S official product page: https://www.prusa3d.com/product/original-prusa-sl1s-speed-3d-printer/
- SL1S reseller spec listing about 100 W while printing: https://multi-3dprint.nl/prusa-sl1s-speed/
- Prusa SL1S launch article with original SL1 context: https://blog.prusa3d.com/introducing-sl1s_fastest_desktop_sla_3d_printer_51436/
- Original Prusa SL1 review/model context: https://www.makerhacks.com/prusa-sl1-review/
- Prusa Pro HT90 official product specs: https://www.prusa3d.com/product/prusa-pro-ht90-eu-230v-2/
- Prusa Knowledge Base HT90 peak power article: https://help.prusa3d.com/article/ht90-power-consumption_776005

## Current Presets

| ID | Printer | Estimate | Confidence | Rationale |
| --- | --- | ---: | --- | --- |
| `bambu-a1-mini` | Bambu Lab A1 mini | 70 W | medium | Review measured about 50 W stabilized after warmup; broader guide lists about 0.09 kW average. |
| `bambu-a1` | Bambu Lab A1 | 95 W | medium | Forum reports include about 95 W during PLA printing; broader guide lists operational draw across a wide range. |
| `bambu-p1p` | Bambu Lab P1P | 100 W | medium | P1 family reports and guides cluster near 0.1 kW average runtime draw. |
| `bambu-p1s` | Bambu Lab P1S | 100 W | medium | Community reports often land from about 60 W to 130 W while printing. |
| `bambu-x1c` | Bambu Lab X1 Carbon | 110 W | medium | Forum reports include about 100 W average and 103-135 W during printing, with short spikes. |
| `bambu-x1e` | Bambu Lab X1E | 120 W | low | Uses X1-family data plus official maximum-power context; average-job measurements were harder to verify. |
| `bambu-h2d` | Bambu Lab H2D | 250 W | low | Larger heated platform and community reports around 200-350 W after high warmup spikes. |
| `prusa-core-one` | Prusa CORE One | 100 W | medium | Original CORE One preset using the public 90 W PLA / 110 W ABS figures. |
| `prusa-core-one-plus` | Prusa CORE One+ | 100 W | high | Official specs list 90 W PLA and 110 W ABS; midpoint used. |
| `prusa-core-one-l` | Prusa CORE One L | 155 W | high | Official specs list 90 W PLA, 155 W PETG, and 215 W ASA; PETG used as a practical middle. |
| `prusa-xl-1-tool` | Original Prusa XL Single-toolhead | 150 W | medium | XL measurements depend strongly on bed tile use; estimate is conservative but below full-bed multi-tool reports. |
| `prusa-xl-2-tool` | Original Prusa XL 2-toolhead | 180 W | medium | Forum measurement reported about 182 W on a 2-toolhead XL with two heated tiles. |
| `prusa-xl-5-tool` | Original Prusa XL 5-toolhead | 200 W | medium | Forum report saw roughly 175-187 W after heatup on a 5-toolhead XL; rounded up. |
| `prusa-mk4s` | Original Prusa MK4S | 100 W | high | Official specs list 80 W PLA and 120 W ABS; midpoint used. |
| `prusa-mk4` | Original Prusa MK4 | 100 W | medium | Forum measurements place MK4 around 80-130 W while running. |
| `prusa-mk3.9s` | Original Prusa MK3.9S | 100 W | low | Based on MK-series guidance and community reports; model-specific data is sparse. |
| `prusa-mk3.5s` | Original Prusa MK3.5S | 100 W | low | Based on MK-series guidance and community reports; model-specific data is sparse. |
| `prusa-mk3s-plus` | Original Prusa i3 MK3S+ | 100 W | medium | Prusa FAQ and forum reports cluster around 80-120 W, often near 100 W. |
| `prusa-mk3s` | Original Prusa i3 MK3S/MK3 | 100 W | medium | Common community estimate for MK3-family runtime draw. |
| `prusa-mk2.5s` | Original Prusa i3 MK2.5S/MK2S | 100 W | low | Legacy estimate from the general i3/MK-series range. |
| `prusa-mini-plus` | Original Prusa MINI+ | 65 W | medium | Community reports range from 40-50 W PLA after warmup to about 100 W in another setup. |
| `prusa-sl1s-speed` | Original Prusa SL1S SPEED | 100 W | medium | Reseller spec lists about 100 W while printing; official page used for model context. |
| `prusa-sl1` | Original Prusa SL1 | 80 W | low | Legacy resin-printer estimate kept separate from SL1S because direct runtime wattage is sparse. |
| `prusa-pro-ht90` | Prusa Pro HT90 | 700 W | low | Official docs list 1800-1900 W peak; average runtime draw depends heavily on chamber/material. |

## Updating Presets

Edit `src/printcost/data/printers.json`. Keep each preset source-backed and label confidence honestly:

- `high`: official runtime consumption values or repeated measured print-job data.
- `medium`: at least one measurement plus corroborating family/spec context.
- `low`: reasonable estimate where public average-runtime measurements are sparse.
