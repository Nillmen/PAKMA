{&SB100: Maximale Variablenanzahl=80}

{&CK12:Bezeichner fÅr Me·datenexport(SID)
{&CK11:Bezeichner fÅr Hilfe-Texte neuerer MenÅpunkte}
{&CK10:Bezeichner fÅr Editier-Sperre ALLER Grafikelemente}
{ ƒnderungen C.Kahmann 1996:
{&CK9: neue Bezeichner fÅr Schieber-Behandlung
{&CK8: 30 Ausgabevariablen statt 20 mîglich seit 29.7.96. Kann an dieser
       Stelle bei Bedarf weiter erhîht werden.}
{ ƒnderungen C.Kahmann 1995:
{&CK7: Bezeichner cm_reduziere_fenster=   305; }

{ ƒnderungen C.Kahmann 1995:
{&CK6: Bezeichner aus PAKDLG verschoben, um in Resource-Datei zu benennen}
{&CK6: Bezeichner aus PAKOUT verschoben, um in Resource-Datei zu benennen}
{&CK6: Bezeichner aus PAKRANGE verschoben, um in Resource-Datei zu benennen}
{&CK6: Bezeichner aus PAKVARS verschoben, um in Resource-Datei zu benennen}
{&CK6: Bezeichner aus PAKEDIT verschoben, um in Resource-Datei zu benennen}
{&CK6: Bezeichner aus MSUTILS verschoben, die nur in Resource-Datei vorkommen}
{&CK6: Bezeichner aus PAKGRAF verschoben, um in Resource-Datei zu benennen}



{ ƒnderungen vom 7-10-94 bis 20-12-94:
{&CK4: 2 neue Bezeichner, die von den neuen Resourcen verwendet werden:}
{&CK5: 4 Bezeichner aus Pakglob verschoben, damit fÅr RC-Datei verfÅgbar}

{ ƒnderungen vom 7-10-94 bis 11-11-94:

{&CK1: Neuer Menuepunkt: cm_balken}
{&CK2: Neue Dialogresource: Dlg_Balkendarstellung}
{&CK3: 4 neue Bezeichner, die von den neuen Resourcen verwendet werden:}

{Weitere Neuerungen:    cm_drucken, cm_druckbit, hlp_drucken, hlp_aendern}

{ ƒnderungen Turtle ab dem 12.4.1995 }

{&TU1: ---: Definition der Konstanten Variable_MaxAnzahl aus MSUTILS hierher verschoben}

unit pakconst;

interface

const

  MENUE = 1;
  cm_createChild = 24339;
  cm_TileChildren = 24336;
  cm_CascadeChildren = 24337;
  cm_beenden = 108;
  cm_anordnen = 109;
  id_dlg_SelScr = 813;
  id_dlg_WaehleAnordnung = 802;
  cm_FensterNeu = 112;
  id_dlg_Bildreihe = 812;
  Dlg_ArrWin = 800;
  Dlg_SelDest = 810;
  id_switchLeft = 815;
  id_switchRight = 816;
  wng_ZuWenigFenster = 3;
  wng_ZuVieleFenster = 2;
  Warnungen = 1;
  wng_ResFensterErr = 4;
  id_neuanord = 814;
  id_delAnord = 811;
  mgb_t_konfsave = 5;
  mgb_z_konfsave = 6;
  mgb_t_konfloesch = 7;
  mgb_z_konfloesch = 8;
  cm_editor = 301;
  hlp_beenden = 9;
  hlp_FensterNeu = 10;
  hlp_anordnen = 11;
  bmp_Statusline = 2;
  bmp_statusbar = 6;
  hlp_datei = 12;
  hlp_eingaben = 13;
  hlp_ausgaben = 14;
  hlp_editor = 15;
  cm_info = 302;
  hlp_info = 16;
  cm_neu_info = 302;
  menu_editor = 2;
  Hotkeys = 1;
  cm_directories = 101;{Dieser MenÅpunkt ist wohl verlorengegangen!}
  dlg_directories = 820;
  id_pakmadir = 821;
  id_tempdir = 822;
  wng_tempdir = 17;
  wng_pakmadir = 18;
  hlp_directories = 19;
  hlp_optionen = 20;
  cm_range = 303;
  Menu_Range = 4;
  hlp_range = 21;
  cm_StartOriginal = 601;
  hlp_startOriginal = 22;
  hlp_kernprogramm = 23;
  wng_prg_nicht_kompl = 24;
  cm_ausgabe = 401;
  Menu_Ausgaben = 5;
  id_beenden = 100;
  id_laden = 110;
  id_speichern = 120;
  id_ausschneiden = 24320;
  id_kopieren = 24321;
  id_einfuegen = 24322;
  id_loeschen = 24323;
  cm_clearall = 24324;
  id_rueckgaengig = 24325;
  id_suchen = 24326;
  id_ersetzen = 24327;
  id_weitersuchen = 24328;

  id_neuzeichnen = 250;
  id_fixiert = 710;
  id_mitbewegen = 715;
  id_relativ = 720;
  id_absolut = 730;
  id_referenz = 740;
  id_bezug = 735;
  id_nullpunkt = 750;
  id_we_zeiger = 500;
  id_we_vektor = 510;
  {&TU4:}
  ID_WE_Vektor_Neu = 512;
  id_we_feder = 520;
  id_we_Widerstandkette = 525;
  id_we_uhr = 535;
  id_we_pfeil = 540;
  id_we_zlinie = 610;
  id_we_zrechteck = 620;
  id_we_kreis = 630;
  id_we_text = 640;
  id_we_vektor_Reihe = 581;
  id_we_benutzer_bitmap = 650;
  id_we_dreieck = 621;
  id_s_gruppe = 2000;
  id_s_zeiger = id_s_gruppe + id_we_zeiger;
  id_s_vektor = id_s_gruppe + id_we_vektor;
  {&TU4:}
  ID_S_Vektor_Neu = ID_S_Gruppe + ID_WE_Vektor_Neu;
  id_s_feder = id_s_gruppe + id_we_feder;
  id_s_Widerstandkette = id_s_gruppe + id_we_Widerstandkette;
  id_s_zlinie = id_s_gruppe + id_we_zlinie;
  id_s_zrechteck = id_s_gruppe + id_we_zrechteck;
  id_s_kreis = id_s_gruppe + id_we_kreis;
  id_s_pfeil = id_s_gruppe + id_we_pfeil;
  id_s_uhr = id_s_gruppe + id_we_uhr;
  id_s_text = id_s_gruppe + id_we_text;
  id_s_vektor_Reihe = id_s_gruppe + id_we_vektor_Reihe;
  id_s_benutzerdefiniertes_bitmap = id_s_gruppe + id_we_benutzer_bitmap;
  id_s_dreieck = id_s_gruppe + id_we_dreieck;
  id_lschwarz = 801;
  id_lweiss = 802;
  id_lblau = 803;
  id_lrot = 804;
  id_lgruen = 805;
  id_lgelb = 806;
  id_ltuerkis = 807;
  id_lviolett = 808;
  id_fschwarz = 851;
  id_fweiss = 852;
  id_fblau = 853;
  id_frot = 854;
  id_fgruen = 855;
  id_fgelb = 856;
  id_ftuerkis = 857;
  id_fviolett = 858;
  id_aus_grossanzeige = 501;
  id_schieber = 505;{&CK9}
  id_schalter = 506;{&CK9}
  id_taster = 507;{&CK9}
  DLG_Grossanzeige = 2050;
  DLG_Schieber = 2051;{&CK9}
  Dlg_Schalter = 2052;{&CK9}
  Dlg_Taster = 2053;{&CK9}
  ID_KontextMenu = 7;
  id_gr_varliste = 101;
  id_gr_feldgr = 102;
  id_gr_nachk = 103;
  id_gr_einheit = 104;
  id_gr_komm = 105;
  id_gr_zuweis = 106;
  id_gr_NurZahl = 107;
  id_aus_graph = 502;
  DLG_Grafendarstellung = 17;
  id_gd_graphenliste = 2100;
  id_gd_graphcombo = 2101;
  id_gd_show_last_version = 2102;
  id_gd_show_all_version = 2103;
  id_gd_show_f = 2104;
  id_gd_show_diff1 = 2105;
  id_gd_show_diff2 = 2106;
  id_gd_show_integral = 2107;
  id_gd_show_average = 2108;
  id_gd_scale_x = 2109;
  id_gd_scale_y = 2110;
  id_gd_standard_typ = 2111;
  id_gd_standard_col = 2112;
  id_gd_clearlast = 2113;
  id_gd_clearall = 2114;
  id_gd_undoall = 2115;
  id_gd_gleichtyp = 2116;
  id_gd_gleichfarb = 2117;
  cm_SaveEditor = 1100;
  cm_loadEditor = 111;
  cm_saveRange = 113;
  cm_loadRange = 114;
  cm_SaveActiveOut = 115;
  cm_loadOut = 116;
  cm_savekonf = 103;
  cm_loadkonf = 102;
  cm_savekonfals = 104;
  cm_loadalt = 117;
  cm_startrepro = 602;
  cm_startmodell = 603;
  cm_restart = 4002;
  hlp_TileChildren = 25;
  hlp_CascadeChildren = 26;
  hlp_ausgabe = 27;
  hlp_ausschneiden = 28;
  hlp_kopieren = 29;
  hlp_einfuegen = 30;
  hlp_neuzeichnen = 31;
  hlp_fixiert = 32;
  hlp_mitbewegen = 33;
  hlp_relativ = 34;
  hlp_absolut = 35;
  hlp_referenz = 36;
  hlp_bezug = 37;
  hlp_nullpunkt = 38;
  hlp_zeiger = 39;
  hlp_vektor = 40;
  hlp_feder = 41;
  hlp_bitmp = 42;
  hlp_uhr = 43;
  hlp_pfeil = 44;
  hlp_zlinie = 45;
  hlp_zrechteck = 46;
  hlp_Kreis = 47;
  hlp_text = 48;
  hlp_SaveEditor = 49;
  hlp_LoadEditor = 50;
  hlp_SaveRange = 51;
  hlp_loadRange = 52;
  hlp_saveActiveOut = 53;
  hlp_loadOut = 54;
  hl_savekonf = 55;
  hlp_savekonf = 55;
  hlp_savekonfals = 56;
  hlp_loadkonf = 57;
  hlp_loadalt = 58;
  hlp_startrepro = 59;
  hlp_startmodell = 60;
  hlp_restart = 61;
  cm_zeigerinstrument = 503;
  {&CK1: Neuer Menuepunkt: cm_balken}
  cm_balken = 504;
  hlp_zeigerinstrument = 62;
  Dlg_Zeigerinstrument = 2060;
  {&CK2: Neue Dialogresource: Dlg_Balkendarstellung}
  Dlg_Balkendarstellung = 2070;
  cm_save_data = 118;
  cm_save_sid = 128;{&CK12}
  cm_load_data = 119;
  cm_Info_Start = 137;
  cm_neu = 232;
  hlp_neu = 63;
  hlp_save_data = 64;
  hlp_load_data = 65;
  hlp_grossanzeige = 66;
  hlp_graphendarstellung = 67;
  hlp_linienfarbe = 68;
  hlp_fuellfarbe = 69;
  hlp_nebeneinander = 70;
  hlp_ueberlappend = 71;
  hlp_helpindex = 72;
  cm_helpindex = 901;
  cm_helpabouthelp = 905;
  hlp_showindex = 72;
  hlp_helpabouthelp = 73;
  hlp_drucken = 75;
  hlp_aendern = 76;
  id_we_bitmap = 530;
  id_s_bitmap = id_s_gruppe + id_we_bitmap;
  hlp_bitmap = 42;
  cur_linie = 3000;
  cur_abs_nullpunkt = 3001;
	cur_rel_nullpunkt = 3015;
	cur_rechteck = 3002;
	cur_kreis = 3003;
	cur_vektor = 3004;
	cur_pfeil = 3005;
	cur_feder = 3006;
	cur_skala = 3016;
	cur_video = 3017;
  cur_bitmap = 3007;
	cur_uhr = 3008;
  cur_text = 3009;
  cur_vektor_Reihe = 3011;
  cur_benutzer_bitmap = 3014;
  cur_dreieck = 3013;
  cm_show_bez = 741;
  hlp_show_bez = 74;
  hlp_startw = 80;{&CK11:Anfang neuer Hilfe-IDs}
  hlp_balkendarstellung = 81;
  hlp_schieber = 82;
  hlp_schalter = 83;
  hlp_taster = 84;
  hlp_stempeln = 85;{&CK11:Ende   neuer Hilfe-IDs}

  cm_varwindow = 304;
  cm_reduziere_fenster = 305;{&CK7:neu}
  id_store_1 = 10001;
  id_store_2 = 10002;
  id_store_3 = 10003;
  id_store_4 = 10004;
  id_draw_1 = 10005;
  id_draw_2 = 10006;
  id_draw_3 = 10007;
  id_draw_4 = 10009;
  startdialog = 8500;
  id_used_1 = 111;
  id_used_2 = 112;
  id_used_3 = 113;
  id_used_4 = 114;
  id_save_1 = 115;
  id_save_2 = 116;
  id_save_3 = 117;
  id_save_4 = 118;
  id_roll = 119;
  id_auto_call = 11112;
  cm_auto_call = 11112;
  id_aendern = 400;{&CK10}
  id_gr_aendern = 402;
  id_clear = 120;
  id_vr_dx = 1000;
  id_vr_fx = 1005;
  id_vr_dy = 1010;
  id_vr_fy = 1015;
  id_draw_current = 1001;
  id_current = 1004;
  cm_copy_to_1 = 1005;
  id_curr_to_1 = 1005;
  id_curr_to_2 = 1005;
  id_curr_to_3 = 1005;
  id_curr_to_4 = 1005;
  id_to_0 = 1015;{&CK9}
  id_to_1 = 1005;
  id_to_2 = 1006;
  id_to_3 = 1007;
  id_to_4 = 1008;
  id_clear_1 = 2001;
  id_clear_2 = 2002;
  id_clear_3 = 2003;
  id_clear_4 = 2004;
  Menu_vars = 6;
  {&CK5: 4 Bezeichner aus Pakglob verschoben, damit fÅr RC-Datei verfÅgbar}
  id_va_x = 1100;
  id_va_y = 1105;
  id_va_fx = 1110;
  id_va_fy = 1115;
  abs_xskal = 1101;
  abs_xbereich = 1102;
  abs_xgraph = 1103;
  abs_xgraphbez = 1104;
  abs_yskal = 1121;
  abs_ybereich = 1122;
  abs_ygraph = 1123;
  abs_ygraphbez = 1124;
  id_y_wie_x = 1113;
  id_bezug_graph = 742;
  cm_drucken = 105;
  cm_druckbit = 106;
  {&CK3: 4 neue Bezeichner, die von den neuen Resourcen verwendet werden:}
  id_hor = 124;
  id_vert = 125;
  id_farbe = 123;
  id_overflow_visible = 126;
  id_changecolor = 127;
  id_maxwert = 128;{&CK9}
  id_minwert = 129;{&CK9}
  id_linear = 131;{&CK9}
  id_logarith = 132;{&CK9}
  {&CK4: 2 neue Bezeichner, die von den neuen Resourcen verwendet werden:}
  abs_xbalken = 1106;
  abs_ybalken = 1126;

  {&CK6: Bezeichner aus PAKDLG verschoben, um in Resource-Datei zu benennen}
  id_namefeld = 50;{.RC/Zeilen:  not found                }
  id_infofeld = 100;{.RC/Zeilen: 357 (info Dialog)         }
  id_bezfeld = 150;{.RC/Zeilen:  not found                         }
  id_auswahl = 200;{.RC/Zeilen: 366 (newVarDialog) 472(Umbenennen)

  {&CK6: Bezeichner aus PAKOUT verschoben, um in Resource-Datei zu benennen}
  cm_clear = 50;{unbenutzte Konstante aus PAKOUT (?)}
  cm_standard = 150;{unbenutzte Konstante aus PAKOUT (?)}
  id_name = 100;{dto. aber benutzt in PAKGRAF}

  {&CK6: Bezeichner aus PAKRANGE verschoben, um in Resource-Datei zu benennen}

  cm_switchto_1 = 110;{.RC/Zeilen:  463                      }
  cm_switchto_2 = 120;{.RC/Zeilen:  464                      }
  cm_switchto_3 = 130;{.RC/Zeilen:  465                      }
  cm_rename = 200;{.RC/Zeilen:                           }
  cm_copyto_1 = 211;{.RC/Zeilen:  474                      }
  cm_copyto_2 = 212;{.RC/Zeilen:  475                      }
  cm_copyto_3 = 213;{.RC/Zeilen:  476                      }
  cm_swapwith_1 = 220;{.RC/Zeilen:  478                      }
  cm_swapwith_2 = 221;{.RC/Zeilen:  479                      }
  cm_swapwith_3 = 222;{.RC/Zeilen:  480                      }
  cm_load = 230;{.RC/Zeilen:  467                      }
  cm_save = 240;{.RC/Zeilen:  468                      }
  cm_cleanup = 250;{.RC/Zeilen:  447                      }
  cm_newvar = 260;{.RC/Zeilen:  453                      }
  cm_delvar = 270;{.RC/Zeilen:  454                      }
  cm_scale = 410;{.RC/Zeilen:  448                      }
  cm_single_scale = 420;{.RC/Zeilen:  449                      }

  {&CK6: Bezeichner aus PAKVARS verschoben, um in Resource-Datei zu benennen}
  id_liste = 300;{.RC/Zeilen: 3579 (Dialog Grafenliste) }
  id_oldname = 500;{.RC/Zeilen: 398(Umbenennen) 308(Virtkey)398(Umbenennen)3584(Grafenliste)}
  id_newname = 510;{.RC/Zeilen: 399 (Umbenennen) usw wie oben        }
  id_editfeld = 600;{.RC/Zeilen: not found                 }
  id_var = 100;{.RC/Zeilen: 365                       }
  id_listbox = 100;{.RC/Zeilen: 347                       }
  id_formula = 200;{.RC/Zeilen: 366                       }
  id_schliessen = 105;

  {&CK6: Bezeichner aus PAKEDIT verschoben, um in Resource-Datei zu benennen}
  cm_Einstellungen = 3000;{.RC/Zeilen:  234                      }
  cm_Textueberpruefung = 3010;{.RC/Zeilen:  235                      }
  id_aindent = 102;{.RC/Zeilen:  280                      }
  id_acheck = 103;{.RC/Zeilen:  281                      }
  id_akompr = 104;{.RC/Zeilen:  282                      }
  id_aassign = 105;{.RC/Zeilen:  283                      }
  id_aformat = 106;{.RC/Zeilen:  284                      }
  key_return = 500;{.RC/Zeilen:  308                      }
  key_down = 510;{.RC/Zeilen:  309                      }

  {&CK6: Bezeichner aus MSUTILS verschoben, die nur in Resource-Datei vorkommen}
  id_ok = 1;{.RC/Zeilen:  hÑufig                   }
  id_cancel = 2;{.RC/Zeilen:  hÑufig                         }

  {&CK6: Bezeichner aus PAKGRAF verschoben, um in Resource-Datei zu benennen}
  id_typ = 600;{.RC/Zeilen:  not found                }
  id_zfarbe = 610;{.RC/Zeilen:  not found                         }
  id_afarbe = 620;{.RC/Zeilen:  not found                         }
  id_scroller = 700;
  id_clearall = 50;

  key_Tab = 900;
  key_ShiftTab = 910;
  key_Up = 930;

  id_vek_xOrt = 3116;
  id_vek_yOrt = 3117;
  id_vek_Breite = 3112;
  id_Vek_Farbe = 3113;
  id_L_FF = 3118;
  id_L_SS = 3119;
  id_L_SS_breite = 3121;
  id_L_FF_breite = 3122;
  id_L_SS_farbe = 3123;
  id_L_FF_farbe = 3124;
  id_btn_relativ = 3126;
  id_btn_absolut = 3127;
  id_btn_fixiert = 3128;
  id_vek_Element_Anzahl = 3101;
  id_verkn_art = 3129;
  id_Leit_elt_Nr = 3131;

  id_fed_breite = 3150;
  id_fed_anzahl = 3155;
  id_vek_x = 3100;
  id_vek_y = 3105;
  id_vek_fx = 3110;
  id_vek_fy = 3115;
  id_breite_bez = 3120;
  id_breite_f = 3125;
  id_pfeil_editierbreite = 3122;
  id_dreh_anf = 3126;
  id_dreh_mitte = 3127;
  id_laenge = 3130;
  id_uhr_t = 3200;
  id_uhr_f = 3210;
  id_textzeile = 3500;
{   id_d_vektor : PChar=('D_Vektor');
      id_d_feder : PChar=('d_feder');
      id_d_bitmap : PChar=('d_bitmap');
      id_d_uhr   : PChar=('d_uhr');
			id_d_text  : PChar=('d_text');
      id_d_pfeil : PChar=('d_breitpfeil');
      id_d_vektor_Reihe : PChar=('D_Vektor_Reihe');}
  {&1}

  xAbstand = 30;
  yAbstand = 0;

{    f_schwarz = rgb(0,0,0);
		f_weiss   = rgb(255,255,255);
    f_blau    = rgb(0,0,255);
    f_rot     = rgb(255,0,0);
    f_gruen   = rgb(0,255,0);
    f_gelb    = rgb(255,255,0);
    f_tuerkis = rgb(0,127,127);
    f_violett = rgb(255,0,255);} {&CK5:alte RGB-Werte waren falsch}

  id_vek_kette = 3132;
  id_vek_polar = 3133;
  id_vek_kartesisch = 3138;
  id_vek_winkel_summe = 3134;
  id_res_vek = 3135;
  id_Fuss = 3111;
  id_res_vek_breite = 3136;
  id_res_vek_farbe = 3137;
  id_WK_anzahl = 3141;
  id_l_breite = 3142;
  id_w_breite = 3143;
  id_l_farbe = 3144;
  id_f_farbe = 3145;
  cur_Widerstandkette = 3012;
  id_WK_f_l = 3154;
  {&TU27:}
  ID_Vek_Schmal = 3140;
  ID_Vek_Normal = 3145;
  ID_Vek_Doppelt = 3150;
  {&TU27:}

  {&TU1: Konstante aus MSUTILS}

  Variable_MaxAnzahl = 255;{&SB100: ge‰ndert}

  id_Spitze = 3114;
  cm_Stempeln = 707;
  id_stempeln_ein = 708;
  id_stempelschritt = 709;
  id_OKV = 101;{&VU:2 neue Bezeichner}
  cm_video_start = 138;

  cm_zwischenspeichern = 4000;
  id_schriftart = 4000;
  id_schriftgroesse = 4001;
  id_schrift_fett = 3501;
  id_bild_horizontal_gespiegelt = 3502;
  id_bild_vertikal_gespiegelt = 3503;

  id_fenster_minimiert = 4100;
  id_fenster_maximiert = 4101;
  id_fenster_individuell = 4102;
  id_fenster_breite = 4103;
  id_fenster_hoehe = 4104;
  id_bild_loeschen = 4105;
  id_bild_zuweisen = 4106;
  id_bild_sichtbar = 4107;
  id_fenster_titel = 4108;
  id_bild_x = 4109;
  id_bild_y = 4110;

  cm_ausgabefenster_optionen = 4200;
  cm_hintergrundbild_exportieren = 4201;

  {Konstanten f¸r bild_status und bild_typ}
  id_bild_keines = 0;
  id_bild_an = 1;
  id_bild_aus = 2;
  id_bild_bmp = 0;
  id_bild_gif = 1;

  {zusammen mit id_ok id-Werte f¸r Speicher- und Laderoutinen von Pakma 2.5}
  id_datei_existiert_bereits = 100;
  id_datei_ist_schreibgeschuetzt = 101;
  id_datei_nicht_gefunden = 200;
  id_falsche_dateigroesse = 201;
	id_falscher_dateityp = 202;

  id_bild_nicht_gespeichert = 0;
  id_bild_master = 1;
  id_bild_slave = 2;

  {Konstanten f¸r speicherbare Elemente - ggf. wie tedwerkzeug erweitern!}
  id_ed_zLinie = 0;
  id_ed_zRechteck = 1;
  id_ED_Vektor = 2;
  id_ed_feder = 3;
  id_ed_Widerstandkette = 4;
  id_ed_bitmap = 5;
  id_ed_kreis = 6;
  id_ED_Pfeil = 7;
  id_ed_uhr = 8;
	id_ed_text = 9;
	id_ed_vektor_Reihe = 10;
	id_ed_grossanzeige = 11;
	id_ed_schieber = 12;
	id_ed_graph = 13;
	id_ed_zeigerinstrument = 14;
	id_ed_balken = 15;
	id_ed_benutzer_bitmap = 16;
	id_ed_dreieck = 17;
	id_ed_skala = 18;
	id_ed_video = 19;
  id_ED_PfeilNeu = 20;

	{Konstanten f¸r neues Hauptmen¸}
	Pakma_Menu = 7;

	id_menue_geladen = 0;
	id_menue_standard = 1;
  id_menue_editor = 2;
  id_menue_ausgaben = 3;
  id_menue_range = 4;
  id_menue_vars = 5;

  cm_externer_kern = 4900;
  id_bitmap_exportieren = 4301;
  id_bitmap_zuweisen = 4300;
  id_bitmap_horizontal = 4302;
  id_bitmap_vertikal = 4303;
  cm_auto_editmodus = 4999;
  id_bild_exportieren = 4998;

  id_nicht_compiliert = 255;
  id_start_original = 0;
  id_start_repro = 2;
  id_start_modell = 1;

  id_erneut_starten = 4002;
  id_alte_messdaten = 4121;
  id_fenster_reihenfolge_aendern = 4202;
  id_fenster_reihenfolge_wiederherstellen = 4203;
  hlp_zu_ladendes_projekt = 5000;
  id_letzte_datei = 6000;{ab hier kommen die ID's f¸r die zuletzt benutzten Dateien}

  hlp_nix = 86;
  id_graphzeichnen_1 = 5111;
  id_graphzeichnen_2 = 5112;
  id_graphzeichnen_3 = 5113;
  id_graphzeichnen_4 = 5114;
  cm_visedit_laden = 5200;
  id_altes_kernprogramm = 4122;

  id_winkel_links = 4302;
  id_winkel_rechts = 4303;

  id_fkeine = 6850;

  id_ldicke0 = 7100;
  id_ldicke1 = 7101;
  id_ldicke2 = 7102;
  id_ldicke3 = 7103;
  id_ldicke4 = 7104;

  id_lart_solid = 7200;
  id_lart_dash = 7201;
  id_lart_dot = 7202;
  id_lart_dashdot = 7203;
  id_lart_dashdotdot = 7204;

  id_dialog_graphdaten = 4010;

implementation

end.