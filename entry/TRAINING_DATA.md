# Training data and regions

**We trained nothing.** No weights or training data of ours are in this entry. The one trained part is Reader V3, which the organisers name as allowed. Section 1 lists what its public record says it was trained on. Section 2 lists where we chose our settings, and section 3 where we ran the method without choosing anything.

## 1. What Reader V3 was trained on

**We rely on the organisers naming Reader V3 as allowed.** We cannot check its training ourselves, and it cannot be repeated from this package.

Its [training configuration](https://github.com/DomRusso2/reader-v3/blob/4a9f1c633d2f30d9b522922ec1cb52c082013183/train_config.json) has **99 rows**. They carry **95 configuration keys**, and they come to **91 pairs of scroll and public segment**. The counts differ for two reasons:
- Four PHerc0139 segments appear in two forms.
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
- **12 rows, on PHerc1667 and PHerc0343P, are listed by name only.** We keep both scrolls closed, so we did not look them up.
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

The first six rows are the envelopes of the early sheet and side experiments. Coordinates are native voxels, z, y, x, with exclusive upper ends. These are development regions; we trained nothing on them.

| Setting | Scroll | Volume | z | y | x |
|---|---|---|---|---|---|
| Sheets, written side | PHerc0306B | 20250521133212, 8.640 um | 7,730–11,754 | 2,298–5,536 | 2,900–6,173 |
| | PHerc0139 | 20250728140407, 9.362 um | 4,263–5,298 | 2,430–4,176 | 3,367–4,521 |
| | PHerc1447 (reserved from 16,198) | 20250521151220, 8.640 um | 11,003–13,979 | 2,227–4,032 | 2,137–5,610 |
| | PHerc0846B, shown separately, excluded from the five-scroll mean | 20250804142305, 9.362 um | 3,917–5,158 | 3,291–3,916 | 2,395–4,056 |
| | PHerc0841 | 20250821151531, 9.366 um | 12,672–15,649 | 2,688–4,513 | 2,880–4,321 |
| | PHerc0211 (reserved from 12,944) | 20250821151803, 9.362 um | 7,872–8,929 | 3,456–4,321 | 2,304–4,321 |
| The filter of step 5: the earlier thinning or the fade | PHerc0841, six tiles on three sheets | the same | 12,760–15,752 | 2,552–4,576 | 2,904–4,488 |
| Step 5 comparison, both coverage rules | PHerc1447, w058 and w060 | 20250521151220, 8.640 um | 11,000–14,256 | 2,288–3,696 | 2,024–5,632 |
| 1,300 stored blocks read across both coverage rules | PHerc1447, w058 and w060 | 20250521151220, 8.640 um | 10,880–14,336 | 2,176–3,712 | 2,048–5,632 |
| Depth, layers, grid and filter tests, reconstructed | PHerc0306B, w074 | 20250521133212, 8.640 um | 8,800–10,120 | 2,464–4,752 | 2,816–5,984 |
| Earlier overlap with a supplied sheet, conservative bound | PHerc0306B, w074 | 20250521133212, 8.640 um | 8,736–10,177 | 2,496–4,801 | 2,976–6,241 |
| 28 individually centred inputs, conservative bound | PHerc0306B, w074 | 20250521133212, 8.640 um | 8,700–10,117 | 2,460–4,741 | 2,940–6,181 |
| Possible storage for the 28 inputs, conservative bound | PHerc0306B, w074 | 20250521133212, 8.640 um | 8,576–10,240 | 2,432–4,864 | 2,816–6,272 |

- **PHerc0841:** the six tiles were read on a finer grid than the first experiments, and that grid reaches beyond the box of the row above. Its bounds come from the 1,901 recorded origins of its crops and the crop's edge of 264 voxels; we checked them against that record. The fade was run on the same grid. Pilot and grid together: z 12,672–15,752, y 2,552–4,576, x 2,880–4,488.
- **The first experiments used crops of 289 voxels.** On PHerc0139, 0846B, 0841 and 0211 that is more than 2.5 mm. The choice of the side window used 264 voxels and left PHerc0846B out of its mean. The entry uses 264 voxels and checks the size of every crop.
- **A separate diagnostic on PHerc0139,** the title window, covered z 9,152–10,736, y 2,816–3,960, x 2,640–4,400. It led to the check of leak; it chose no setting.
- **PHerc0306B, winding w074** (w and a number is a winding of the scroll, as in the organisers' data). We reconstructed the fine grid from the sheet coordinates and the original eligibility rules. The counts and an intermediate checkpoint match the historical run. Four of 1,637 inputs extended beyond the early box. The 264-voxel inputs include all 207 coarser inputs. The 289-voxel staging buffers reached another 25 voxels at each upper end.
- **PHerc1447.** We used 1,472 distinct crop origins across the two coverage rules. Of these, 214 extended outside the early box and only 12 were fully stored. Missing blocks were filled with zero. The latest input ended 1,942 voxels below the listed boundary. The highest stored block read ended 1,862 voxels below that boundary. Our log of reads records only stored blocks. Some model inputs start below the lowest recorded X coordinate because missing blocks contribute zeros.
- **How to read the development ranges.** The new block and centred-input ranges use exclusive upper ends. Each box encloses a possibly sparse set. For the separate 28 centred w074 inputs we have conservative bounds. The exact origins and blocks read remain unverified.

## 3. Where the method was run, and nothing was chosen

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

- The centre checks used separate development crops. These ranges include every crop visited, even if it supplied no clear nodes. PHerc0211 also helped select the side window. No published centre is required by the default method.
- **PHerc0358 and PHerc0846A** were kept apart and looked at once, with the same thinning as the package. The check measured the shape of the sheets and the written side. **PHerc0358 passed both:** the side agreed with the organisers' centre on 96.4%. **PHerc0846A failed on the shape of the sheets.** The ink was rendered and looked at there, as pictures, without labels and without a verdict: nothing in them was written down as letters.
- The inputs listed in the tables of sections 2 and 3 on judged volumes end before their listed upper thirds. PHerc0358 is a judged volume, but its block lies far below its highest third, which starts at z 9,829; PHerc0813 and PHerc0211 likewise.

**Two reserved thirds were used in earlier work, and nothing in this package comes from them.** Between 15 and 18 December 2026, in work with another aim, we used data from the reserved highest third of two judged volumes. Published detectors with fixed weights, Reader V3 among them, were run there:
- **PHerc0191** (volume 20250821151635, reserved from z 12,651): a search for ink was scheduled on 128 windows, and 45 of them reach above that limit. Two detectors, one of them Reader V3, were also compared at 9 places, 5 of them starting at z 12,672 to 15,616. A wider search and its reviews followed on 16 and 17 December; some of the sheets traced there also lie above the limit.
- **PHerc0125** (volume 20250821151825, reserved from z 13,893): two detectors, one of them Reader V3, were run on slices 14,448 to 14,463. Parts of the scan were also rebuilt and sheets traced above the limit, and some settings of that other work were chosen there.

Our records show no training on either region. No weight, setting or other part of this package was chosen there. This account holds only what left a written record. The prize rules allow running a model on the reserved regions during development; they forbid training on them.
