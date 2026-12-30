* ICS55
.subckt ics55_bgr vdd g vref t0 t1 t2 t3 t4
Xbias_ref bp bp vdd vdd pmod3p3_lp w=4u l=4u nf=1 mr=1
Xbias_out0 tail bp vdd vdd pmod3p3_lp w=4u l=4u nf=1 mr=1
Xbias_out1 tail bp vdd vdd pmod3p3_lp w=4u l=4u nf=1 mr=1
XRbias_0 bp bias_1 g re_ppo_sab_3t w=0.6u l=110u mr=1 flag_cc=1
XRbias_1 bias_1 bias_2 g re_ppo_sab_3t w=0.6u l=110u mr=1 flag_cc=1
XRbias_2 bias_2 bias_3 g re_ppo_sab_3t w=0.6u l=110u mr=1 flag_cc=1
XRbias_3 bias_3 bias_4 g re_ppo_sab_3t w=0.6u l=110u mr=1 flag_cc=1
XRbias_4 bias_4 g g re_ppo_sab_3t w=0.6u l=110u mr=1 flag_cc=1
Xload0 vref bp vdd vdd pmod3p3_lp w=4u l=4u nf=1 mr=1
Xload1 vref bp vdd vdd pmod3p3_lp w=4u l=4u nf=1 mr=1
Xload2 vref bp vdd vdd pmod3p3_lp w=4u l=4u nf=1 mr=1
Xdp0_p diode bank tail vdd pmod3p3_lp w=9u l=3u nf=1 mr=1
Xdp0_n amp single tail vdd pmod3p3_lp w=9u l=3u nf=1 mr=1
Xnm0_ref diode diode g g nmod3p3_lp w=10u l=8u nf=1 mr=1
Xnm0_out0 amp diode g g nmod3p3_lp w=10u l=8u nf=1 mr=1
Xdp1_p diode bank tail vdd pmod3p3_lp w=9u l=3u nf=1 mr=1
Xdp1_n amp single tail vdd pmod3p3_lp w=9u l=3u nf=1 mr=1
Xnm1_ref diode diode g g nmod3p3_lp w=10u l=8u nf=1 mr=1
Xnm1_out0 amp diode g g nmod3p3_lp w=10u l=8u nf=1 mr=1
Xdp2_p diode bank tail vdd pmod3p3_lp w=9u l=3u nf=1 mr=1
Xdp2_n amp single tail vdd pmod3p3_lp w=9u l=3u nf=1 mr=1
Xnm2_ref diode diode g g nmod3p3_lp w=10u l=8u nf=1 mr=1
Xnm2_out0 amp diode g g nmod3p3_lp w=10u l=8u nf=1 mr=1
Xdp3_p diode bank tail vdd pmod3p3_lp w=9u l=3u nf=1 mr=1
Xdp3_n amp single tail vdd pmod3p3_lp w=9u l=3u nf=1 mr=1
Xnm3_ref diode diode g g nmod3p3_lp w=10u l=8u nf=1 mr=1
Xnm3_out0 amp diode g g nmod3p3_lp w=10u l=8u nf=1 mr=1
Xpull0 vref amp g g nmod3p3_lp w=10u l=8u nf=1 mr=1
Xpull1 vref amp g g nmod3p3_lp w=10u l=8u nf=1 mr=1
Xpull2 vref amp g g nmod3p3_lp w=10u l=8u nf=1 mr=1
Xpull3 vref amp g g nmod3p3_lp w=10u l=8u nf=1 mr=1
Xpull4 vref amp g g nmod3p3_lp w=10u l=8u nf=1 mr=1
Xpull5 vref amp g g nmod3p3_lp w=10u l=8u nf=1 mr=1
Xpull6 vref amp g g nmod3p3_lp w=10u l=8u nf=1 mr=1
Xwake kick bp vdd vdd pmod3p3_lp w=1u l=4u nf=1 mr=1
Xsense kick vref g g nmod3p3_lp w=1u l=2u nf=1 mr=1
Xstart amp kick g g nmod3p3_lp w=0.5u l=8u nf=1 mr=1
Xpair_pair_unit g g single vpnp1p2_2x_lp
Xpair_pair_bank0 g g emit vpnp1p2_2x_lp
Xpair_pair_bank1 g g emit vpnp1p2_2x_lp
Xpair_pair_bank2 g g emit vpnp1p2_2x_lp
Xpair_pair_bank3 g g emit vpnp1p2_2x_lp
Xpair_pair_bank4 g g emit vpnp1p2_2x_lp
Xpair_pair_bank5 g g emit vpnp1p2_2x_lp
Xpair_pair_bank6 g g emit vpnp1p2_2x_lp
Xpair_pair_bank7 g g emit vpnp1p2_2x_lp
XRfeed_0 vref mid g re_ppo_sab_3t w=0.6u l=37.8u mr=1 flag_cc=1
XRone_0 mid one_1 g re_ppo_sab_3t w=0.6u l=36.0u mr=1 flag_cc=1
XRone_1 one_1 one_2 g re_ppo_sab_3t w=0.6u l=36.0u mr=1 flag_cc=1
XRone_2 one_2 one_3 g re_ppo_sab_3t w=0.6u l=36.0u mr=1 flag_cc=1
XRone_3 one_3 one_4 g re_ppo_sab_3t w=0.6u l=36.0u mr=1 flag_cc=1
XRone_4 one_4 one_5 g re_ppo_sab_3t w=0.6u l=36.0u mr=1 flag_cc=1
XRone_5 one_5 single g re_ppo_sab_3t w=0.6u l=36.0u mr=1 flag_cc=1
XRmany_0 mid many_1 g re_ppo_sab_3t w=0.6u l=36.0u mr=1 flag_cc=1
XRmany_1 many_1 many_2 g re_ppo_sab_3t w=0.6u l=36.0u mr=1 flag_cc=1
XRmany_2 many_2 many_3 g re_ppo_sab_3t w=0.6u l=36.0u mr=1 flag_cc=1
XRmany_3 many_3 many_4 g re_ppo_sab_3t w=0.6u l=36.0u mr=1 flag_cc=1
XRmany_4 many_4 many_5 g re_ppo_sab_3t w=0.6u l=36.0u mr=1 flag_cc=1
XRmany_5 many_5 bank g re_ppo_sab_3t w=0.6u l=36.0u mr=1 flag_cc=1
XRptat_0 bank emit g re_ppo_sab_3t w=0.6u l=36.035u mr=1 flag_cc=1
XRbase_0 mid base_1 g re_ppo_sab_3t w=0.6u l=77.4u mr=1 flag_cc=1
XRbase_1 base_1 base_2 g re_ppo_sab_3t w=0.6u l=77.4u mr=1 flag_cc=1
XRbase_2 base_2 base_3 g re_ppo_sab_3t w=0.6u l=77.4u mr=1 flag_cc=1
XRbase_3 base_3 trim4 g re_ppo_sab_3t w=0.6u l=77.4u mr=1 flag_cc=1
XRcode0_0 trim0 g g re_ppo_sab_3t w=0.6u l=61.2u mr=1 flag_cc=1
Xsw0 trim0 t0 g g nmod3p3_lp w=4u l=0.5u nf=1 mr=1
XRcode1_0 trim1 code1_1 g re_ppo_sab_3t w=0.6u l=61.2u mr=1 flag_cc=1
XRcode1_1 code1_1 trim0 g re_ppo_sab_3t w=0.6u l=61.2u mr=1 flag_cc=1
Xsw1 trim1 t1 trim0 g nmod3p3_lp w=4u l=0.5u nf=1 mr=1
XRcode2_0 trim2 code2_1 g re_ppo_sab_3t w=0.6u l=61.2u mr=1 flag_cc=1
XRcode2_1 code2_1 code2_2 g re_ppo_sab_3t w=0.6u l=61.2u mr=1 flag_cc=1
XRcode2_2 code2_2 code2_3 g re_ppo_sab_3t w=0.6u l=61.2u mr=1 flag_cc=1
XRcode2_3 code2_3 trim1 g re_ppo_sab_3t w=0.6u l=61.2u mr=1 flag_cc=1
Xsw2 trim2 t2 trim1 g nmod3p3_lp w=4u l=0.5u nf=1 mr=1
XRcode3_0 trim3 code3_1 g re_ppo_sab_3t w=0.6u l=61.2u mr=1 flag_cc=1
XRcode3_1 code3_1 code3_2 g re_ppo_sab_3t w=0.6u l=61.2u mr=1 flag_cc=1
XRcode3_2 code3_2 code3_3 g re_ppo_sab_3t w=0.6u l=61.2u mr=1 flag_cc=1
XRcode3_3 code3_3 code3_4 g re_ppo_sab_3t w=0.6u l=61.2u mr=1 flag_cc=1
XRcode3_4 code3_4 code3_5 g re_ppo_sab_3t w=0.6u l=61.2u mr=1 flag_cc=1
XRcode3_5 code3_5 code3_6 g re_ppo_sab_3t w=0.6u l=61.2u mr=1 flag_cc=1
XRcode3_6 code3_6 code3_7 g re_ppo_sab_3t w=0.6u l=61.2u mr=1 flag_cc=1
XRcode3_7 code3_7 trim2 g re_ppo_sab_3t w=0.6u l=61.2u mr=1 flag_cc=1
Xsw3 trim3 t3 trim2 g nmod3p3_lp w=4u l=0.5u nf=1 mr=1
XRcode4_0 trim4 code4_1 g re_ppo_sab_3t w=0.6u l=61.2u mr=1 flag_cc=1
XRcode4_1 code4_1 code4_2 g re_ppo_sab_3t w=0.6u l=61.2u mr=1 flag_cc=1
XRcode4_2 code4_2 code4_3 g re_ppo_sab_3t w=0.6u l=61.2u mr=1 flag_cc=1
XRcode4_3 code4_3 code4_4 g re_ppo_sab_3t w=0.6u l=61.2u mr=1 flag_cc=1
XRcode4_4 code4_4 code4_5 g re_ppo_sab_3t w=0.6u l=61.2u mr=1 flag_cc=1
XRcode4_5 code4_5 code4_6 g re_ppo_sab_3t w=0.6u l=61.2u mr=1 flag_cc=1
XRcode4_6 code4_6 code4_7 g re_ppo_sab_3t w=0.6u l=61.2u mr=1 flag_cc=1
XRcode4_7 code4_7 code4_8 g re_ppo_sab_3t w=0.6u l=61.2u mr=1 flag_cc=1
XRcode4_8 code4_8 code4_9 g re_ppo_sab_3t w=0.6u l=61.2u mr=1 flag_cc=1
XRcode4_9 code4_9 code4_10 g re_ppo_sab_3t w=0.6u l=61.2u mr=1 flag_cc=1
XRcode4_10 code4_10 code4_11 g re_ppo_sab_3t w=0.6u l=61.2u mr=1 flag_cc=1
XRcode4_11 code4_11 code4_12 g re_ppo_sab_3t w=0.6u l=61.2u mr=1 flag_cc=1
XRcode4_12 code4_12 code4_13 g re_ppo_sab_3t w=0.6u l=61.2u mr=1 flag_cc=1
XRcode4_13 code4_13 code4_14 g re_ppo_sab_3t w=0.6u l=61.2u mr=1 flag_cc=1
XRcode4_14 code4_14 code4_15 g re_ppo_sab_3t w=0.6u l=61.2u mr=1 flag_cc=1
XRcode4_15 code4_15 trim3 g re_ppo_sab_3t w=0.6u l=61.2u mr=1 flag_cc=1
Xsw4 trim4 t4 trim3 g nmod3p3_lp w=4u l=0.5u nf=1 mr=1
Xcomp0 amp vref g mom_3t lf=30u nf=80 bm=1 tm=3 mr=1 shielding=0
Xcomp1 amp vref g mom_3t lf=30u nf=80 bm=1 tm=3 mr=1 shielding=0
Xcomp2 amp vref g mom_3t lf=30u nf=80 bm=1 tm=3 mr=1 shielding=0
Xcomp3 amp vref g mom_3t lf=30u nf=80 bm=1 tm=3 mr=1 shielding=0
.ends ics55_bgr
