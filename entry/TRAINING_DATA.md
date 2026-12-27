# Training data and regions

**No network trained by us is in this package.** No weights or training data of ours are in this entry. In development we trained networks that are not used here, also on two judged volumes, PHerc1447 and PHerc0211, below their reserved thirds; section 4 lists where. Corrected on 23 December 2026: this page said before that we had trained nothing. The one trained part is Reader V3, which the organisers name as allowed. Section 1 lists what its public record says it was trained on. Section 2 lists where we chose our settings, and section 3 where else we ran the method or other detectors, or measured a scan. Two choices used places of section 3: the side window (PHerc0211, also in section 2) and one decision on the output (PHerc0358, below its table).

**In December 2026 we also ran detectors with fixed weights, among them Reader V3, the reader of this package, in the reserved thirds of two judged volumes, PHerc0191 (759 finished windows reach into it) and PHerc0125.** The prize rules allow this; they forbid training there. By our records nothing was trained there, and we found no record that anything for this package was chosen there: [what ran in the reserved thirds](#what-ran-in-the-reserved-thirds). One cross-section of another judged volume, PHerc1447, is an open case (same part): it may lie in the reserved third. By our records no detector ran on it.

## 1. What Reader V3 was trained on

**We rely on the organisers naming Reader V3 as allowed.** We cannot check its training ourselves, and it cannot be repeated from this package.

Its [training configuration](https://github.com/DomRusso2/reader-v3/blob/4a9f1c633d2f30d9b522922ec1cb52c082013183/train_config.json) has **99 rows**. They carry **95 configuration keys**, and they come to **91 pairs of scroll and public segment**. The counts differ for two reasons:
- Eight PHerc0139 segments appear in two forms.
- The configuration's own names do not always match the public ones. Its `pherc0139-w028`, for example, is the public segment w044, and its `w043` and `20260112000000-w043_2026011217` are one segment.

| Scroll | Rows | Configuration keys | Public segments | Volume of the surface |
|---|---:|---:|---:|---|
| PHerc0139 | 34 | 30 | 26 | 25 rows on 20250728140407 (9.362 um), 9 on 20260102150214 (2.399 um) |
| PHerc0500P2 | 18 | 18 | 18 | 20250820143440 (9.362 um) |
| PHerc0009B | 14 | 14 | 14 | 20250521125136 (8.64 um) |
| PHerc0814 | 9 | 9 | 9 | 8 on 20250804134230 (9.362 um), 1 on 20260309142202 (2.399 um) |
| PHercParis4 | 8 | 8 | 8 | 20260411134726 (2.4 um) |
| PHerc0172 | 4 | 4 | 4 | 20241024131838 (7.91 um) |
| PHerc1667 | 6 | 6 | 6 | by name only |
| PHerc0343P | 6 | 6 | 6 | by name only |
| **All** | **99** | **95** | **91** | |

**None of these scrolls is among the 13 judged volumes.**

**What the boxes below are, and are not:**
- **Each box is that of the whole segment** on the named volume, from the organisers' catalogue: native voxels, z, y and x, the catalogue's numbers rounded down. **It is not the part that was used.** The list does not say which parts carried labels or which patches were drawn. The catalogue ranges cannot establish the training footprint and may differ from the extents in individual surface headers.
- **12 rows, on PHerc1667 and PHerc0343P, are listed by name only.** For this table we did not look up the six on PHerc1667; in other work we opened the label pictures of all six, to look for blank places, and used scan data or labels of four of them (w013, w018, w028 and w029). For the six on PHerc0343P we read only the published headers of the meshes and volumes, no scan data and no labels.
- **The volume of each row is inferred, not stated.** The list names its surfaces by paths on the author's machine. The match to a public segment and volume comes from other public records: the segment names, the catalogue and Reader V2's manifest.
- **Three boxes are not consistent.** Two on PHerc0500P2 reach past the size of their volume. One on PHerc0009B fits in this record but not in another record of the same segment. They are given as the catalogue states them and marked.
- **Six rows use labels made by another model,** one that this entry keeps out (named in [THIRD_PARTY.md](THIRD_PARTY.md)). Their labels come from a public archive of labels that model made.
- **Earlier stages.** Reader V3 continues an earlier stage, and that one continues Reader V2. The author states they used the "same data + labels". We have only the author's word for that.

| Scroll | Segment, as the list names it | Form | Public segment | Volume | z | y | x | Note |
|---|---|---|---|---|---|---|---|---|
| PHerc0139 | pherc0139-w016 | `public_2p4_level2_zmean4` | 20250108000004-w029_2025010827 | 20260102150214 | 4116-30345 | 8715-17786 | 9097-18463 |  |
| PHerc0139 | pherc0139-w035 | `public_2p4_level2_zmean4` | 20260317000000-w035_2026031718 | 20260102150214 | 8462-28748 | 8638-17560 | 8585-18647 |  |
| PHerc0139 | pherc0139-w039 | `public_2p4_level2_zmean4` | 20260302000000-w039_2026030210 | 20260102150214 | 6849-29504 | 8363-17914 | 8229-18968 |  |
| PHerc0139 | pherc0139-w040 | `public_2p4_level2_zmean4` | 20250831000000-w040_2025083102 | 20260102150214 | 7495-29690 | 8112-18134 | 8042-19141 |  |
| PHerc0139 | pherc0139-w041 | `public_2p4_level2_zmean4` | 20260108000000-w041_2026010816 | 20260102150214 | 7554-29451 | 8103-18211 | 7974-19254 |  |
| PHerc0139 | pherc0139-w043 | `public_2p4_level2_zmean4` | 20260112000000-w043_2026011217 | 20260102150214 | 7858-29332 | 8071-18188 | 7828-19299 |  |
| PHerc0139 | pherc0139-w017 | `public_2p4_level2_zmean4` | 20250108000005-w030_2025010818 | 20260102150214 | 4062-30338 | 8659-17811 | 8999-18509 | labels made by another model, see THIRD_PARTY.md |
| PHerc0139 | pherc0139-w028 | `public_2p4_level2_zmean4` | 20260115000000-w044_2026011522 | 20260102150214 | 7812-29285 | 7980-18282 | 7788-19420 | labels made by another model, see THIRD_PARTY.md |
| PHerc0139 | pherc0139-w029 | `public_2p4_level2_zmean4` | 20260126000000-w045_2026012619 | 20260102150214 | 8038-29212 | 7889-18333 | 7652-19443 | labels made by another model, see THIRD_PARTY.md |
| PHercParis4 | phercparis4-w00 | `public_2p4_level2_zmean4` | 20231016151002 | 20260411134726 | 46997-73951 | 13747-24178 | 14277-20494 |  |
| PHercParis4 | phercparis4-w01 | `public_2p4_level2_zmean4` | 20230702185753 | 20260411134726 | 29404-73936 | 11652-24402 | 14064-21217 |  |
| PHercParis4 | phercparis4-w02 | `public_2p4_level2_zmean4` | 20231031143852 | 20260411134726 | 29395-59328 | 11505-20190 | 14747-21425 |  |
| PHercParis4 | phercparis4-w03 | `public_2p4_level2_zmean4` | 20231106155351 | 20260411134726 | 29391-59340 | 11173-20368 | 14597-21741 |  |
| PHercParis4 | phercparis4-w05 | `public_2p4_level2_zmean4` | 20231012184424 | 20260411134726 | 29389-72973 | 10705-25064 | 13456-22412 |  |
| PHercParis4 | phercparis4-w06 | `public_2p4_level2_zmean4` | 20231210121321 | 20260411134726 | 29393-72980 | 10640-25241 | 13215-22480 |  |
| PHercParis4 | phercparis4-w07 | `public_2p4_level2_zmean4` | 20231007101619 | 20260411134726 | 29368-72989 | 10217-25539 | 12641-22985 |  |
| PHercParis4 | phercparis4-w09 | `public_2p4_level2_zmean4` | 20230929220926 | 20260411134726 | 45668-70572 | 10798-25466 | 12739-23504 |  |
| PHerc0814 | pherc0814-46527 | `public_2p4_level2_zmean4` | 20260226000000-46527_2um_try2 | 20260309142202 | 8590-16160 | 9345-16802 | 10361-17438 | labels made by another model, see THIRD_PARTY.md |
| PHerc0139 | w035 | `native_9p362_level0` | 20260317000000-w035_2026031718 | 20250728140407 | 2814-8028 | 2285-4568 | 1804-4416 |  |
| PHerc0139 | w039 | `native_9p362_level0` | 20260302000000-w039_2026030210 | 20250728140407 | 2397-8225 | 2202-4632 | 1719-4504 |  |
| PHerc0139 | w040 | `native_9p362_level0` | 20250831000000-w040_2025083102 | 20250728140407 | 2574-8274 | 2144-4689 | 1673-4549 |  |
| PHerc0139 | w041 | `native_9p362_level0` | 20260108000000-w041_2026010816 | 20250728140407 | 2589-8214 | 2126-4690 | 1643-4570 |  |
| PHerc0139 | w044 | `native_9p362_level0` | 20260115000000-w044_2026011522 | 20250728140407 | 2654-8170 | 2103-4721 | 1601-4617 |  |
| PHerc0009B | 20250510172804 | `native_8p64_116kev` | the same | 20250521125136 | 2557-6408 | 3908-4978 | 1263-6928 |  |
| PHerc0009B | 20250511200236 | `native_8p64_116kev` | the same | 20250521125136 | 4308-8188 | 3411-4239 | 3119-6999 |  |
| PHerc0009B | 20250919064353 | `native_8p64_116kev` | 20250919064353-auto_grown_20250918234353791 | 20250521125136 | 1694-8255 | 3556-4839 | 1984-7262 |  |
| PHerc0009B | 20250919123506 | `native_8p64_116kev` | 20250919123506-auto_grown_20250919053506178_inp_hr | 20250521125136 | 1218-8252 | 3401-4517 | 2030-7410 |  |
| PHerc0009B | 20250919124722 | `native_8p64_116kev` | 20250919124722-auto_grown_20250919054722721_inp_hr | 20250521125136 | 1154-8220 | 3304-4616 | 2610-7309 |  |
| PHerc0009B | 20250919124917 | `native_8p64_116kev` | 20250919124917-auto_grown_20250919054917419_inp_hr | 20250521125136 | 1332-8142 | 3369-4331 | 2827-6450 |  |
| PHerc0009B | 20250919125302 | `native_8p64_116kev` | 20250919125302-auto_grown_20250919055302061 | 20250521125136 | 2129-8129 | 3406-4470 | 2091-7054 |  |
| PHerc0009B | 20250919125605 | `native_8p64_116kev` | 20250919125605-auto_grown_20250919055605407 | 20250521125136 | 1394-8039 | 3405-4693 | 1076-6669 |  |
| PHerc0009B | 20250919130642 | `native_8p64_116kev` | 20250919130642-auto_grown_20250919060642061 | 20250521125136 | 1403-8365 | 3623-4776 | 2069-7124 |  |
| PHerc0009B | 20250919131352 | `native_8p64_116kev` | 20250919131352-auto_grown_20250919061352722_inp_hr | 20250521125136 | 1410-8544 | 3631-5192 | 2182-7334 |  |
| PHerc0009B | 20250919131642 | `native_8p64_116kev` | 20250919131642-auto_grown_20250919061642215_inp_hr | 20250521125136 | 2121-8471 | 4091-4821 | 3829-7297 |  |
| PHerc0009B | 20250919132115 | `native_8p64_116kev` | 20250919132115-auto_grown_20250919062115592_inp_hr | 20250521125136 | 1495-8407 | 3622-4913 | 898-7250 | box not consistent with the volume or with another record; not verified |
| PHerc0009B | 20250919135433 | `native_8p64_116kev` | 20250919135433-auto_grown_20250919065433578_inp_hr | 20250521125136 | 1311-8115 | 3328-4437 | 765-7345 |  |
| PHerc0009B | 20250919135915 | `native_8p64_116kev` | 20250919135915-auto_grown_20250919065915092_inp_hr | 20250521125136 | 1979-8302 | 3403-4564 | 1956-7205 |  |
| PHerc0139 | 20250108000000-w025_2025010863 | `native_v2_0139` | the same | 20250728140407 | 1558-8181 | 2332-4458 | 1927-4228 |  |
| PHerc0139 | 20250108000001-w026_2025010854 | `native_v2_0139` | the same | 20250728140407 | 1619-8479 | 2278-4490 | 1911-4234 |  |
| PHerc0139 | 20250108000002-w027_2025010845 | `native_v2_0139` | the same | 20250728140407 | 1626-8501 | 2274-4501 | 1891-4266 |  |
| PHerc0139 | 20250108000003-w028_2025010836 | `native_v2_0139` | the same | 20250728140407 | 1646-8445 | 2274-4509 | 1871-4278 |  |
| PHerc0139 | 20250108000005-w030_2025010818 | `native_v2_0139` | the same | 20250728140407 | 1701-8444 | 2224-4549 | 1833-4320 |  |
| PHerc0139 | 20250223000000-w059_2025022312 | `native_v2_0139` | the same | 20250728140407 | 1535-8156 | 1677-5028 | 1308-4854 |  |
| PHerc0139 | 20251226000000-w055_2025122611 | `native_v2_0139` | the same | 20250728140407 | 1743-8462 | 1787-4999 | 1345-4790 |  |
| PHerc0139 | 20260112000000-w043_2026011217 | `native_v2_0139` | the same | 20250728140407 | 2666-8183 | 2129-4702 | 1632-4607 |  |
| PHerc0139 | 20260115000001-w056_2026011514 | `native_v2_0139` | the same | 20250728140407 | 1811-8442 | 1775-5014 | 1338-4810 |  |
| PHerc0139 | 20260126000000-w045_2026012619 | `native_v2_0139` | the same | 20250728140407 | 2712-8152 | 2091-4743 | 1595-4654 |  |
| PHerc0139 | 20260127000000-w057_2026012713 | `native_v2_0139` | the same | 20250728140407 | 1424-8409 | 1699-5021 | 1330-4821 |  |
| PHerc0139 | 20260130000000-w031_2026013019 | `native_v2_0139` | the same | 20250728140407 | 1753-8412 | 2222-4559 | 1807-4338 |  |
| PHerc0139 | 20260203000000-w032_2026020303 | `native_v2_0139` | the same | 20250728140407 | 1722-8452 | 2196-4580 | 1794-4378 |  |
| PHerc0139 | 20260206000000-w042_2026020613 | `native_v2_0139` | the same | 20250728140407 | 2648-8171 | 2144-4684 | 1677-4579 |  |
| PHerc0139 | 20260206000002-w054_2026020617 | `native_v2_0139` | the same | 20250728140407 | 1820-8415 | 1804-4975 | 1361-4780 |  |
| PHerc0139 | 20260210000000-w058_2026021020 | `native_v2_0139` | the same | 20250728140407 | 1521-8374 | 1693-5038 | 1318-4835 |  |
| PHerc0139 | 20260219000000-w033_2026021913 | `native_v2_0139` | the same | 20250728140407 | 1745-8422 | 2196-4594 | 1771-4383 |  |
| PHerc0139 | 20260219000001-w048_2026021912 | `native_v2_0139` | the same | 20250728140407 | 2855-8084 | 2047-4802 | 1562-4720 |  |
| PHerc0139 | 20260227000000-w052_2026022705 | `native_v2_0139` | the same | 20250728140407 | 1530-8360 | 1791-4940 | 1399-4747 |  |
| PHerc0139 | 20260302000001-w050_2026030220 | `native_v2_0139` | the same | 20250728140407 | 2997-7919 | 2249-4712 | 1469-3320 |  |
| PHerc0814 | 20250925161630-auto_grown_20250925161630 | `native_v2_0814` | 20250925161630-auto_grown_20250925161630635 | 20250804134230 | 1130-5694 | 2079-4287 | 1557-4398 |  |
| PHerc0814 | 20250925182632-auto_grown_20250925182632 | `native_v2_0814` | 20250925182632-auto_grown_20250925182632715 | 20250804134230 | 1104-5518 | 1881-4395 | 1440-4468 |  |
| PHerc0814 | 20250925204843-auto_grown_20250925204843 | `native_v2_0814` | 20250925204843-auto_grown_20250925204843950 | 20250804134230 | 785-4704 | 1445-4815 | 963-4466 |  |
| PHerc0814 | 20250925212701-auto_grown_20250925212701 | `native_v2_0814` | 20250925212701-auto_grown_20250925212701145 | 20250804134230 | 1544-5082 | 2357-3825 | 2075-3837 |  |
| PHerc0814 | 20250925222237-auto_grown_20250925222237 | `native_v2_0814` | 20250925222237-auto_grown_20250925222237459 | 20250804134230 | 1603-5061 | 2393-3732 | 2105-3836 |  |
| PHerc0814 | 20250926051122-auto_grown_20250926051122 | `native_v2_0814` | 20250926051122-auto_grown_20250926051122829 | 20250804134230 | 1058-5947 | 1839-4383 | 1330-4386 |  |
| PHerc0814 | 20250926165636-auto_trace_20250926165636 | `native_v2_0814` | 20250926165636-auto_trace_20250926165636789 | 20250804134230 | 793-5197 | 1462-4843 | 974-4441 |  |
| PHerc0814 | 20250926203608-auto_grown_20250926203608 | `native_v2_0814` | 20250926203608-auto_grown_20250926203608932 | 20250804134230 | 979-5141 | 1639-4766 | 1139-4454 |  |
| PHerc0500P2 | 20250609204953-z_dbg_gen_00612 | `native_v2_0500P2` | the same | 20250820143440 | 2204-6589 | 1341-2185 | 282-3126 |  |
| PHerc0500P2 | 20250611132918-z_dbg_gen_00302_inp_hr | `native_v2_0500P2` | the same | 20250820143440 | 1640-6486 | 1143-2122 | 313-3344 |  |
| PHerc0500P2 | 20250611133823-z_dbg_gen_00130_inp_hr | `native_v2_0500P2` | the same | 20250820143440 | 1467-6570 | 1423-2214 | 1740-3262 |  |
| PHerc0500P2 | 20250611134135-z_dbg_gen_00331_inp_hr | `native_v2_0500P2` | the same | 20250820143440 | 1378-6585 | 1215-2203 | 241-3248 |  |
| PHerc0500P2 | 20250611153340-z_dbg_gen_00275 | `native_v2_0500P2` | the same | 20250820143440 | 2752-6590 | 1767-2191 | 1516-3181 |  |
| PHerc0500P2 | 20250611153346-z_dbg_gen_00286_inp_hr | `native_v2_0500P2` | the same | 20250820143440 | 2358-6436 | 706-2077 | 678-3236 |  |
| PHerc0500P2 | 20250611153347-z_dbg_gen_00105_inp_hr | `native_v2_0500P2` | the same | 20250820143440 | 2355-6396 | 1529-2186 | 1939-3473 |  |
| PHerc0500P2 | 20250611154256-z_dbg_gen_00354_inp_hr | `native_v2_0500P2` | the same | 20250820143440 | 1468-6487 | 925-2109 | 276-3511 |  |
| PHerc0500P2 | 20250611161023-z_dbg_gen_00205_inp_hr | `native_v2_0500P2` | the same | 20250820143440 | 1642-6575 | 1568-2202 | 1891-3293 |  |
| PHerc0500P2 | 20250611161415-z_dbg_gen_00411_inp_hr | `native_v2_0500P2` | the same | 20250820143440 | 1827-6433 | 733-2099 | 586-3390 |  |
| PHerc0500P2 | 20250611170257-z_dbg_gen_00308_inp_hr | `native_v2_0500P2` | the same | 20250820143440 | 1164-7346 | 1159-4665 | 217-3667 | box not consistent with the volume or with another record; not verified |
| PHerc0500P2 | 20250611171318-z_dbg_gen_00440_inp_hr | `native_v2_0500P2` | the same | 20250820143440 | 2162-6428 | 999-2377 | 886-3453 |  |
| PHerc0500P2 | 20250611171745-z_dbg_gen_00225_inp_hr | `native_v2_0500P2` | the same | 20250820143440 | 2119-6997 | 1531-2175 | 651-2358 |  |
| PHerc0500P2 | 20250611172135-z_dbg_gen_00346_inp_hr | `native_v2_0500P2` | the same | 20250820143440 | 1663-6388 | 1146-2200 | 1081-3888 |  |
| PHerc0500P2 | 20250611173014-z_dbg_gen_00506_inp_hr | `native_v2_0500P2` | the same | 20250820143440 | 1630-6930 | 1291-2203 | 806-3212 |  |
| PHerc0500P2 | 20250628074500-500P2_front | `native_v2_0500P2` | the same | 20250820143440 | 1213-7108 | 1194-2218 | 250-3476 | box not consistent with the volume or with another record; not verified |
| PHerc0500P2 | 20250716055227-z_dbg_gen_00260_inp_hr | `native_v2_0500P2` | the same | 20250820143440 | 3317-5703 | 1150-1846 | 391-2003 |  |
| PHerc0500P2 | 20250716055228-z_dbg_gen_00333_inp_hr | `native_v2_0500P2` | the same | 20250820143440 | 2395-5005 | 1374-2149 | 631-2426 |  |
| PHerc0172 | 20250917143559-w062_20250917143559205_fl | `native_v2_0172` | 20250917143559-w062_20250917143559205_flatboi | 20241024131838 | 1577-13026 | 1108-5892 | 1881-7438 |  |
| PHerc0172 | 20250926112011-w078_20250926112011918_fl | `native_v2_0172` | 20250926112011-w078_20250926112011918_flatboi | 20241024131838 | 1443-13736 | 828-5200 | 1272-7746 |  |
| PHerc0172 | 20250926113336-w079_20250926113336891_fl | `native_v2_0172` | 20250926113336-w079_20250926113336891_flatboi | 20241024131838 | 2556-13734 | 824-6208 | 1372-7922 |  |
| PHerc0172 | 20250926114310-w080_20250926114310705_fl | `native_v2_0172` | 20250926114310-w080_20250926114310705_flatboi | 20241024131838 | 2291-12943 | 779-5046 | 1372-7936 |  |
| PHerc1667 | pherc1667-w013 | `public_2p4_level2_zmean4` | - | - | by name only | |  |  |
| PHerc1667 | pherc1667-w018 | `public_2p4_level2_zmean4` | - | - | by name only | |  |  |
| PHerc1667 | pherc1667-w023 | `public_2p4_level2_zmean4` | - | - | by name only | |  |  |
| PHerc1667 | pherc1667-w031 | `public_2p4_level2_zmean4` | - | - | by name only | |  |  |
| PHerc1667 | pherc1667-w028 | `public_2p4_level2_zmean4` | - | - | by name only | |  | labels made by another model, see THIRD_PARTY.md |
| PHerc1667 | pherc1667-w029 | `public_2p4_level2_zmean4` | - | - | by name only | |  | labels made by another model, see THIRD_PARTY.md |
| PHerc0343P | 20250511003658-tifxyz | `native_v2_0343P` | - | - | by name only | |  |  |
| PHerc0343P | 20250902170435--5_b2 | `native_v2_0343P` | - | - | by name only | |  |  |
| PHerc0343P | 20250902170441--4_b2 | `native_v2_0343P` | - | - | by name only | |  |  |
| PHerc0343P | 20250902170447--3_b2 | `native_v2_0343P` | - | - | by name only | |  |  |
| PHerc0343P | 20250902171202--2_b2 | `native_v2_0343P` | - | - | by name only | |  |  |
| PHerc0343P | 20250902171204--1_b2 | `native_v2_0343P` | - | - | by name only | |  |  |

**OPEN.** The prize page does not say whether this public record of an allowed model is enough in place of the regions actually used.

## 2. Where our settings were chosen

The first six rows are the envelopes of the early sheet and side experiments. Coordinates are native voxels, z, y, x, with exclusive upper ends. These are development regions. On some of them we also trained networks that are not in this package (section 4).

| Setting | Scroll | Volume | z | y | x |
|---|---|---|---|---|---|
| Sheets, written side | PHerc0306B | 20250521133212, 8.640 um | 7,730–11,754 | 2,298–5,536 | 2,900–6,173 |
| | PHerc0139 | 20250728140407, 9.362 um | 4,263–5,298 | 2,430–4,176 | 3,367–4,521 |
| | PHerc1447 (reserved from 16,198) | 20250521151220, 8.640 um | 11,003–13,979 | 2,227–4,032 | 2,137–5,610 |
| | PHerc0846B, shown separately, kept out of the five-scroll mean after the rule had failed there | 20250804142305, 9.362 um | 3,917–5,158 | 3,291–3,916 | 2,395–4,056 |
| | PHerc0841 | 20250821151531, 9.366 um | 12,672–15,649 | 2,688–4,513 | 2,880–4,321 |
| | PHerc0211 (reserved from 12,944) | 20250821151803, 9.362 um | 7,872–8,929 | 3,456–4,321 | 2,304–4,321 |
| The filter of step 5: the earlier thinning or the fade | PHerc0841, six tiles on three sheets | 20250821151531, 9.366 um | 12,760–15,752 | 2,552–4,576 | 2,904–4,488 |
| Step 5 comparison, both coverage rules | PHerc1447, w058 and w060 | 20250521151220, 8.640 um | 11,000–14,256 | 2,288–3,696 | 2,024–5,632 |
| 1,300 stored blocks read across both coverage rules | PHerc1447, w058 and w060 | 20250521151220, 8.640 um | 10,880–14,336 | 2,176–3,712 | 2,048–5,632 |
| Depth, layers, grid and filter tests, reconstructed | PHerc0306B, w074 | 20250521133212, 8.640 um | 8,800–10,120 | 2,464–4,752 | 2,816–5,984 |
| Earlier overlap with a supplied sheet, conservative bound | PHerc0306B, w074 | 20250521133212, 8.640 um | 8,736–10,177 | 2,496–4,801 | 2,976–6,241 |
| 28 individually centred inputs, conservative bound | PHerc0306B, w074 | 20250521133212, 8.640 um | 8,700–10,117 | 2,460–4,741 | 2,940–6,181 |
| Possible storage for the 28 inputs, conservative bound | PHerc0306B, w074 | 20250521133212, 8.640 um | 8,576–10,240 | 2,432–4,864 | 2,816–6,272 |

- **PHerc0841:** the six tiles were read on a finer grid than the first experiments, and that grid reaches beyond the first PHerc0841 box in the table. Its bounds come from the 1,901 recorded origins of its crops and the crop's edge of 264 voxels; we checked them against that record. The fade was run on the same grid. Pilot and grid together: z 12,672–15,752, y 2,552–4,576, x 2,880–4,488.
- **The first experiments used crops of 289 voxels.** On PHerc0139, 0846B, 0841 and 0211 that is more than 2.5 mm. The choice of the side window used 264 voxels and left PHerc0846B out of its mean. The entry uses 264 voxels and checks the size of every crop.
- **A separate diagnostic on PHerc0139,** the title window, covered z 9,152–10,736, y 2,816–3,960, x 2,640–4,400. It led to a check, on PHerc0841, of how far ink scores spill off their own sheet (10 to 14 voxels away). That check has nothing to do with training data in a test. The window chose no setting.
- **PHerc0306B, winding w074** (w and a number is a winding of the scroll, as in the organisers' data). We reconstructed the fine grid from the sheet coordinates and the original eligibility rules. The counts and an intermediate checkpoint match the historical run. Four of 1,637 inputs extended beyond the early box. The 264-voxel inputs include all 207 coarser inputs. The 289-voxel staging buffers reached another 25 voxels at each upper end.
- **PHerc1447.** We used 1,472 distinct crop origins across the two coverage rules. Of these, 214 extended outside the early box and only 12 were fully stored. Missing blocks were filled with zero. In this comparison the latest input ended 1,942 voxels below the listed boundary, and the highest stored block read ended 1,862 voxels below it. The blocks of another test, on which we trained, reach higher: to z 14,592, which is 1,606 voxels below the boundary (section 4). The coarse sections for the papyrus share reach slice 15,283 (section 3). Our log of reads records only stored blocks. Some model inputs start below the lowest recorded X coordinate because missing blocks contribute zeros.
- **How to read the development ranges.** The new block and centred-input ranges use exclusive upper ends. Each box encloses a possibly sparse set. For the separate 28 centred w074 inputs we have conservative bounds. The exact origins and blocks read remain unverified.

## 3. Where else the method was run or a scan was measured

| Why | Scroll | Volume | z | y | x |
|---|---|---|---|---|---|
| Fibre rule against the published centre, 47 input crops | PHerc0125 | 20250821151825, 9.362 um | 4,796–13,380 | 2,876–5,316 | 1,980–6,340 |
| Fibre rule against the published centre, 52 input crops | PHerc0813 | 20250821151723, 9.362 um | 4,668–10,820 | 2,108–6,340 | 2,492–6,596 |
| Fibre rule against the published centre, 19 input crops | PHerc0211 | 20250821151803, 9.362 um | 4,412–9,540 | 3,644–4,676 | 1,980–5,188 |
| **Last check, spent on 20 December 2026,** with the same thinning as the package | PHerc0358 | 20250821151737, 9.362 um | 3,840–4,352 | 1,408–3,968 | 1,792–2,176 |
| | PHerc0846A | 20250728152254, 9.362 um | 6,912–7,424 | 3,456–3,840 | 2,560–5,120 |
| Same bytes as the reference route, and the container | PHerc0813 | 20250821151723, 9.362 um | 6,400–6,784 | 5,376–5,888 | 3,072–3,840 |
| Stop and resume, run time | PHerc0139 | 20250728140407, 9.362 um | 9,216–10,368 | 2,816–3,968 | 3,072–3,968 |
| | PHerc0211 | 20250821151803, 9.362 um | 7,128–9,768 | 3,584–4,736 | 1,920–5,248 |
| Share of papyrus, behind the run times in [README.md](README.md) and [CHECKLIST.md](CHECKLIST.md): 24 coarse sections (level 2) of each scroll. **No detector ran for it** | PHerc0139<br>PHerc0211<br>PHerc0257<br>PHerc0306B<br>PHerc0841<br>PHerc1447<br>PHerc1545 | 20250728140407, 9.362 um<br>20250821151803, 9.362 um<br>20250821151750, 9.362 um<br>20250521133212, 8.640 um<br>20250821151531, 9.366 um<br>20250521151220, 8.640 um<br>20250821151648, 9.362 um | 2,672–11,208<br>4,768–9,048<br>6,076–12,192<br>4,376–13,092<br>3,556–14,732<br>4,684–15,284<br>4,796–13,556 | whole | whole |
| Comparison with another program on six boxes, 22 and 23 December 2026; its result is in [SPEED.md](../SPEED.md#the-second-scroll-pherc1447) | PHerc1447 | 20250521151220, 8.640 um | 12,928–14,208 | 2,048–2,944 | 2,816–4,224 |
| Search for ink with Reader V3 and Hecate, 130 published surface patches, 91 of them scored, 19 December | PHerc0826 | 20250821151701, 9.362 um | 2,944–11,136 | 2,560–6,144 | 1,408–6,528 |
| The same two detectors, 739 published patches, 18 December. On patches of this survey an earlier fibre rule was tuned on 19 December; it failed and was dropped | PHerc0125 | 20250821151825, 9.362 um | 4,352–13,824 | 2,688–5,632 | 1,024–7,296 |
| The same two detectors, on all 56 sheets that we traced and kept, and on shifted and mirrored copies of 10 of them, 17 and 18 December | PHerc0125 | 20250821151825, 9.362 um | 1,152–13,440 | 1,792–5,504 | 1,792–6,912 |
| Scan quality on 7 patches of each scroll, 19 December. **No detector ran for it** | PHerc0257<br>PHerc0813<br>PHerc0826<br>PHerc1545 | 20250821151750, 9.362 um<br>20250821151723, 9.362 um<br>20250821151701, 9.362 um<br>20250821151648, 9.362 um | 5,888–12,416<br>4,864–11,264<br>3,072–10,752<br>4,480–13,440 | 2,048–5,376<br>3,968–6,528<br>2,816–5,632<br>2,304–4,864 | 2,816–5,120<br>3,584–5,504<br>2,560–4,608<br>1,920–4,608 |
| Blocks fetched on 20 December for a network that we did not train; some of those of PHerc1447 and PHerc1545 served to check the share of papyrus | PHerc0257<br>PHerc1447<br>PHerc1545 | 20250821151750, 9.362 um<br>20250521151220, 8.640 um<br>20250821151648, 9.362 um | 5,888–12,544<br>4,608–12,544<br>4,608–13,312 | 2,176–5,760<br>2,688–5,760<br>1,792–4,864 | 2,816–5,248<br>1,792–5,888<br>1,920–5,760 |

- **This table is not a list of every study.** The rows from the comparison on are outer boxes of the blocks read or fetched; for the 56 sheets we also read coarse overviews of the whole width, up to z 12,288. Blocks inside the boxes of sections 2 to 4 served in more studies than are named here, on PHerc1447 and PHerc0211 among others. PHerc0125 was also used below its reserved third, in two volumes of one scan and in its raw projections, to rebuild parts of the scan and to measure its quality; we do not give those boxes. On 21 December the sheet finder and Reader V3 also ran on four of the 47 crops of the first row.
- The centre checks used separate development crops. These ranges include every crop visited, even if it supplied no clear nodes. PHerc0211 also helped select the side window. No published centre is required by the default method.
- **The share of papyrus:** we counted the voxels that are not 0, on these sections and, as a check, in 147 crops of the full scans. Of these crops, 93 lie on judged volumes: 28 on PHerc0211, 21 on PHerc1447 and 44 on PHerc1545. Their places were not saved; we worked them out again from the program, and all lie inside boxes given on this page. On PHerc0211 these crops, and on 20 December a calibration of the last check, used blocks in z 4,352–9,600, y 3,584–4,736, x 1,920–5,248. Of the seven scrolls, PHerc0211, 0257, 1447 and 1545 are judged. Their sections end below their reserved thirds, which start at z 12,944, 12,581, 16,198 and 13,974.
- **PHerc0358 and PHerc0846A** were the last check, with the same thinning as the package. **The block of each was read in one run. By our records, no scan of PHerc0846A had been opened before; the scan of PHerc0358 had.** Corrected on 23 December 2026: this page said before that both scrolls were kept apart and looked at once. For PHerc0358 that was wrong.
  - On 18 and 19 December 2026 we measured the scan of PHerc0358 up to slice 9,727, ran Reader V3 and Hecate, another public detector, on the patch that won the First Letters prize, up to slice 9,697, compared them with the winners' published ink map, and tried there the earlier fibre rule that had been tuned on PHerc0125. It failed and was dropped.
  - On 19 December other studies used the same patch: of sheets, air gaps and scan quality, and one that ran the same two detectors on it again as a control. On 22 December, after the check, further studies measured the direction of its fibres and tested on it ways to notice a jump between pressed sheets. Some of these studies set rules of their own on it.
  - The organisers' centre file of PHerc0358, used in the check, had been in use here since 18 December.
  - These are the uses of PHerc0358 that we found in our records; there may be others. In all of them, the scan slices we read and the places we scored lie below the reserved third, which starts at z 9,829. The patch, its ink map and the winners' published picture of it also reach into that third; about half of the picture lies there. On 18 December we recovered the bare scan from the picture, that half included, to show it on a page of our own. By our records we opened no scan file there and scored nothing there.
  - Both blocks of the check were placed by another published set of traced surfaces (ATLAS-15k), where many sheets are traced. The one on PHerc0358 lies at least 640 voxels from every mesh of the winning team that we held.
  - One decision uses the stored result of the check: we did not rescale the output with a fixed floor at .25, because on PHerc0358 that would have blacked out more than half of the sampled points on the sheet faces. [README.md](README.md) advises against it for both blocks, where the median at these points was .23 and .19. We found no other setting of the package in our records that was chosen on either scroll.

  The check measured the shape of the sheets and the written side. **PHerc0358 passed both:** the side agreed with the organisers' centre on 96.4%. **PHerc0846A failed on the shape of the sheets.** The ink was rendered and looked at there, as pictures, without labels and without a verdict: nothing in them was written down as letters.
- The inputs listed in the tables of sections 2 and 3 on judged volumes end before their listed upper thirds. PHerc0358 is a judged volume, but the block of the check lies far below its highest third, which starts at z 9,829. The closest are blocks of PHerc0257, PHerc0813 and PHerc0125, up to z 12,544, 11,264 and 13,824; their reserved thirds start at 12,581, 11,328 and 13,893. The highest z of each judged volume in these tables, and where its reserved third starts: PHerc0125 13,824 and 13,893; PHerc0211 9,768 and 12,944; PHerc0257 12,544 and 12,581; PHerc0358 4,352 and 9,829; PHerc0813 11,264 and 11,328; PHerc0826 11,136 and 11,280; PHerc1447 15,284 and 16,198; PHerc1545 13,556 and 13,974. These are the inputs of the tables only. The other work we found on PHerc0358 read its scan files up to slice 9,727; a published picture that we used reaches higher (above). Other work on PHerc0191 and PHerc0125 read their reserved thirds, and one cross-section of PHerc1447 is an open case (next part).

### What ran in the reserved thirds

Between 15 and 18 December 2026, in work with another aim, we used scan data from the reserved highest third of at least two judged volumes, PHerc0191 and PHerc0125. For one cross-section of another, PHerc1447, we do not know (below). Published detectors with fixed weights ran on the first two: two of the Challenge's `ink_9um` model, Reader V3, and Hecate. **By our records, nothing was trained on either region. We found no record that a weight, setting or other part of this package was chosen there.** Some constants of the program were set by hand, and no record says why. Corrected on 23 December 2026: this page said before that nothing in this package was chosen there. Our records cannot prove that. The prize rules allow running a model on the reserved regions during development; they forbid training on them.

- **PHerc0191** (volume 20250821151635, reserved from z 12,651; the scan ends at 18,977). Corrected on 23 December 2026: this page gave counts only for the first 128 scheduled windows, 45 of which reach above the limit. It left out most of what ran there. It also said that 5 of the 9 places below start at z 12,672 to 15,616. These are heights of the points from which the sheets were traced, and only 4 of the 9 were traced from there. A fifth was traced from z 12,032, and its box just crosses the limit. By our records:
  - **A search for ink, 15 and 16 December.** We traced sheets in windows of 512 voxels a side. Two detectors with fixed weights scored them, both from the Challenge's `ink_9um` model (`hybrid_3d2d`, seeds 42 and 43, step 75,000). Of 2,384 scheduled windows, 885 reach above the limit. **1,975 windows were finished: 759 reach above the limit, and 683 of these lie wholly above it.** The highest ends at z 18,176.
  - In that search 8,601 sheets were scored; 3,751 of them come from windows that reach above the limit. Here and below we count a sheet by its window, or by its box if it was enlarged. The other 409 windows stopped while the scan was loading. Of these, 126 reach above the limit, and parts of the scan may have been read there too.
  - **Repeats of that search, 15 and 16 December.** The same two detectors scored many of these sheets again: on a second projection, turned by 90, 180 or 270 degrees, and at 181 places on enlarged sheets, for which more of the scan was read. The largest repeat was 6,000 sheets turned by 180 degrees. A scoring is one sheet in one view, read by both detectors. With the first ones there were about 17,900 scorings. **About 7,900 of them are of sheets that reach above the limit.** None ends higher than z 18,176. A few trial runs stayed below the limit.
  - **Reader V3 and Hecate, 16 December.** They were compared at 9 places, on enlarged sheets. 5 of these reach above the limit, up to z 16,128. One of the 5, near z 14,080, was then traced or rebuilt three times, and both detectors ran on it each time. Reviews of the results followed until 17 December.
  - **Reader V3 is also the reader of this package.** We found no record that one of these runs decided that, but the comparison above did test it on this scroll before we built the package. The organisers name Reader V3 as allowed. They do not name Hecate, and we do not know its training list, so we left it out.
- **PHerc0125** (volume 20250821151825, reserved from z 13,893). We also used a second volume made from the same scan, 20261202110721, and the scan's raw projections, 20250720091415. In the numbering of the second volume the reserved third starts at about z 13,930. Corrected on 23 December 2026: this page left out the second volume, the number of studies and the late read. It gave the slices of the detector run as 14,448 to 14,463, which is the numbering of the second volume.
  - **52 studies used data from above the limit,** by our records, from 16 to 18 December. Two of them used only a published fibre map or a copy of an earlier picture. Most worked at slices 14,448 to 14,463 of the second volume. The studies rebuilt parts of the scan and traced sheets, and some settings of that other work were chosen there. The coarsest blocks fetched, of the second volume, reach z 16,384.
  - One of these reads, on 18 December, came after we had forbidden them to ourselves.
  - **One detector run that we found, 17 December:** Reader V3 and Hecate, on one patch of 0.15 x 0.69 mm in several versions, 16 slices thick, at about slices 14,410 to 14,425 of the volume named first. The patch came from that volume and from our own reconstruction of the same scan's raw projections.
- **PHerc1447, one open case** (volume 20250521151220, reserved from z 16,198). On 16 December 2026 we also rebuilt one thin cross-section of this scroll from raw projections of a second scan (20261205165557, 8.139 um), to compare reconstruction programs. The detector rows that we took from the projections lie within about 9 mm above and below it, except two small trial reads of six rows each, about 35 and 39 mm away. We have not placed the cross-section in the judged volume, so we cannot say whether it, or anything read for it, lies in the reserved third. By our records no ink detector ran on it.

**Published data that reaches into reserved thirds:**
- **PHerc0358:** we held and looked at published pictures that reach into its reserved third, and recovered the bare scan from one of them for display (above). By our records we opened no scan file there and ran no model there, and we found nothing in this package that comes from it.
- **Centre files:** those of the organisers for PHerc0125, PHerc0358 and PHerc0826, which we held and used in other work, also give points inside the reserved thirds. They hold no scan data.

This is what we found in our written records. Closed test folders, other machines and deleted files were not searched, and a run that left no record cannot be found, so there may be more.

## 4. Networks we trained that are not in this package

From 16 December 2026 on we trained networks and small classifiers, to find a better ink reader. **None of them is in this package.** The table gives where, in native voxels, with exclusive upper ends. Each row is the outer box of a sparse set of blocks, except the two rows of the flattened sheet of PHerc0814.

| Scroll | Volume | z | y | x | What was trained |
|---|---|---|---|---|---|
| PHerc1447 (reserved from 16,198) | 20250521151220, 8.640 um | 10,880–14,592 | 2,176–4,096 | 2,048–5,632 | Reader V3, taught further on published ink labels of w058 and w060 by YoussefMoNader (possibly made with a model's help); four runs on 20 December. Further training on 24 December, a small new network, on the labels of w060 |
| PHerc0211 (reserved from 12,944) | 20250821151803, 9.362 um | 8,064–8,960 | 3,840–4,096 | 2,688–3,584 | small networks, on 24 December; the published labels were made by a machine; their own record calls them the winning First Letters map of this scroll, cut at 0.5 |
| PHerc0306B | 20250521133212, 8.640 um | 7,168–11,904 | 1,920–5,888 | 2,688–6,400 | small networks and classifiers on ink labels of w074 (drawn with Reader V3 in view); Reader V3 taught further, and new networks, on Reader V3's own scores. Small networks again on 24 December |
| PHerc0846B | 20250804142305, 9.362 um | 4,224–5,120 | 3,200–3,840 | 2,304–4,224 | small networks and classifiers, some on a flattened sheet |
| PHerc0814 | 20250804134230, 9.362 um | 3,456–3,968 | 2,944–3,968 | 1,536–2,304 | small networks and classifiers |
| PHerc0814 | 20260309142202, 2.399 um | 13,312–16,384 | 9,216–12,288 | 14,336–16,896 | small networks |
| PHerc0814, flattened sheet 46527 | 20260309142202, 2.399 um | 11,552–15,825 | 9,289–14,308 | 13,965–17,240 | small networks; the part we trained on, with the layers read |
| PHerc0814, the same sheet | 20250804134230, 9.362 um | 3,194–4,294 | 2,745–3,989 | 1,594–2,501 | small networks; the same part |
| PHerc0841 | 20260319124803, 2.403 um | 4,608–7,680 | 12,288–15,360 | 14,848–16,896 | small networks |

- **By our records, nothing was trained on the highest third of a judged volume.** Two judged volumes are among these. The blocks of PHerc1447 end 1,606 voxels below that third; the box also holds 124 blocks between the two taught parts. The blocks of PHerc0211 end 3,984 voxels below it.
- **What it changed here:** nothing. The comparison planned for PHerc1447 failed: the taught reader found 3.7 points less ink than Argus V3, another public reader (90% interval -7.4 to +0.1; +4 was needed), and 1.5 points less than plain Reader V3 (no interval was computed), at 5% false alarms. That test ended there, and the package keeps Reader V3 unchanged.
- **The flattened sheet of PHerc0814:** we trained on a part of it. The two rows are the box of that part, worked out from our records and rounded outward. They include the layers read, which reach 37 or 38 voxels to each side of the sheet on the finer scan and about 10 on the coarser. Corrected on 24 December 2026: before, the rows gave the box of the whole sheet and called it an outer bound. It was not quite one. On the finer scan the trained part of the sheet begins 16 voxels (0.04 mm) before that box in y, and the layers read begin 52 voxels (0.12 mm) before it; the new row is rounded outward by 4 voxels more. On the coarser scan the sheet stays inside that box, and the layers read end 9 voxels (0.08 mm) after it in y.
- **The labels of the other rows** are published ink labels or hand strokes by others. They, too, may have been made with a model's help.
- Networks trained only on made-up data are left out.
- This is what we found in our written records up to 24 December 2026, 16:10. Closed test folders, other machines and deleted files were not searched, and a run that left no record cannot be found, so there may be more.
