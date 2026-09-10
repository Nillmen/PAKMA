{************************************************
 *             P A K M A  f¸r Windows           *
 *                                              *
 *               Unit MSUTILS                   *
 ************************************************

 Diese Unit stellt hilfreiche Prozeduren zur Verf¸gung, die nicht objektgebunden sind.

{$A+,B-,D+,F-,G+,I+,L+,N-,R+,S+,V+,W+,X+}
{$M 8192,640000} {&TU43: Ver‰ndert: 286-Code generieren und Bereichs¸berpr¸fung ein}

{&SB2: Schriftart und -grˆﬂe ver‰nderbar}
{&SB3: Hintergrundbild}
{&SB6: transparente Bitmaps}
{&SB7: Zus‰tze wegen neuer Speicherroutinen}
{&SB11: Transparente Bitmaps}
{&SB19: Benutzerdefiniertes Bitmap}

{ ƒnderungen 97:}
{&CK7a-e: neue Prozedur ZEICHNE_TEXT_PT, die wie ZEICHNE_TEXT funktioniert,
       jedoch kînnen Textgrî·e, Ausrichtung und Normal/Fett beim Aufruf
       mit angegeben werden}
{&CK8a-d: Freigabe des Polygon-Objekts in PRUEFE_BEREICH im Falle von
			 Prozedurabbruch bei EXIT ergÑnzt; fÅhrte zur Ansammlung von Speicher-
			 leichen.
{&CK9: neue Werkzeug-Konstante ED_SCHIEBER
{&CX10:neuer Record TSCHIEBEREIGENREC fÅr Eigenschaften von Schiebern
{&CK11:Funktion realSTR formatiert real48-Zahlen auf maximal 4 Nachkommastellen
			 zur Ausgabe als Schieber-Bereichsgrenze

{ ƒnderungen 95:}

{&CK6:2 Bezeichner fÅr Resourcen nach PAKCONST verschoben}

{ ƒnderungen vom 28-11-94 bis 20.12.:}

{&CK4: Bezeichner 'Balken' ergÑnzt}
{&CK5: RGB-Werte fÅr Violett waren falsch}

{ ƒnderungen vom 7-10-94 bis 11-11-94:}


{&CK1: Neue Werkzeug-Konstante 'ed_balken' f¸r Balkendarstellung}
{&CK2: Funktion 'truncieren' aus PAKGRAF hierher verschoben, damit sie
			 auch in PAKBALK verwendet werden kann}
{&CK3: Funktion 'trim' erweitert, da gewisse Nullstrings zu Absturz fÅhren
			 kînnen!}

{ ƒnderungen Turtle ab dem 4.4.1995 }

{ *** Erste ‹berarbeitung Turtle vom 4.4. bis zum 11.4.1995 *** }

{&TU1: Trim: Im Copy-Befehl eine Berechnung vermieden}
{&TU2: Innerhalb_P: Eine sichere Zuweisung in else-Zweig verbannt}
{&TU3: Innerhalb_R: Komplette Routine durch eine schnellere ersetzt, alte Version als Kommentar erhalten}
{&TU4: Datei_Extension: Eine Variable durch direkten Einsatz der Formel gespart, Zeit- und Raumgewinn}
{&TU5: Trim: ƒnderung &CK3 nochmals ge‰ndert. Ist nur sicher f¸r Compilerschalter Kurzschluﬂ !}
{&TU6: Abstand_P_P: Die Variablen d_x und d_y durch direkten Einsatz der Argumente erspart}
{&TU7: Datei_Extension: Nicht benˆtigte Variable Temp auskommentiert}
{&TU8: Abstand_P_L: Alte Routine durch eine schnellere ersetzt. Dabei die neuen Prozeduren
                    MinMax und LotFussPunkt implementiert}
{&TU9: Zeichne_Vektor: Einige Optimierungen hinsichtlich Tempo durch Neueinf¸hren von 2 Integer-
                    Variablen und Streichung einiger real48-Variablen vorgenommen}
{&TU10: Zeichne_Vektor: ‹berfl¸ssige Klammern gelˆscht}
{&TU11: ---: Integration des neuen Typs Vektor_Schmal}
{&TU12: ---: Integration des neuen Typs Vektor_Doppelt}
{&TU13: Abstand_P_P: ƒnderung TU6 am 7.4.95 r¸ckg‰ngig gemacht, Var's sind zur Typumwandlung nˆtig}
{&TU14: Zeichne_Vektor: Eine ¸berfl¸ssige Sicherheitsabfrage (P1 = P1?) gestrichen}
{&TU15: Zeichne_Feder: Runderneuert, Geschwindigkeit gesteigert, Feder verschˆnt (Stielchen)}
{&TU16: Zeichne_Kreis: Eine TRect-Variable und einen Proz-Aufruf durch direkten Argumenteinsatz gespart}
{&TU17: Zeichne_Pfeil: Die beiden als Konstanten verwendeten real48-Variablen SpitzenLaenge und
                       SpitzenBreite in den Konstantenteil der Unit verschoben und in
											 Pfeil_SpitzenLaenge und Pfeil_SpitzenBreite umbenannt}
{&TU18: Zeichne_Pfeil: Optimierung hinsichtlich Tempo und Speicherbedarf}
{&TU19: ---: Integration des neuen Typs Pfeil_OhneEcke}
{&TU20: GetPfeilRegion: Diese Routine an die ƒnderungen in Zeichne_Pfeil angepaﬂt}
{&TU21: Zeichne_Uhr: Einen Aufruf von Rechteck durch direkte Umwandlung eingespart}
{&TU22: Zeichne_Text: Konstante TextHoehe in Konst.-Deklarationsteil verschoben und Text_Hoehe genannt}
{&TU23: Zeichne_Zahl: Die Variable MainFontRec wurde durch direkten Einsatz des ¸bergebenen var-Parameters
                      eingespart}
{&TU24: Zeichne_Zahl: Die Variable t1 durch direkten Argumenteinsatz erspart}
{&TU25: Zeichne_Zahl:
        Zeichne_Zahl_Schnell: Beide Routinen wurden dadurch beschleunigt, daﬂ eine Umstellung der
                              B¸ndigkeit nicht mehr erfolgt und jeweils nur ein Aufruf von TextOut
															nˆtig ist.
                              Bei den Ver‰nderungen wurde das Erscheinungsbild der Ausgabe gering-
															f¸gig korrigiert.
															Auﬂerdem wurde auf eine strikte(!!!) Differenzierung zwischen den Typen
															shortstring und Array of Char Wert gelegt. Dadurch konnten diverse Fehler bei
                              z.B. leerer Variablenliste nun vermieden werden.
															ACHTUNG: Die B¸ndigkeit wird nun nicht mehr explizit umgestellt !!!}
{&TU26: Zeichne_Zahl: Einheit wird nun auch ge-Trim-t;
											ACHTUNG: All diese Trim's sollten bei der Eingabe(!!!) vorgenommen werden}
{&TU27: Zeichne_Rahmen:
        Pruefe_Bereich: Konstanten in den Const.-Deklarationsteil am Unit-Beginn verschoben und
                        eindeutiger benannt}
{&TU28: Zeichne_Rahmen:
        Pruefe_Bereich: Berechnungen durch Einf¸hrung neuer Variabler f¸r den ‰uﬂeren Rahmen erspart,
                        auﬂerdem konnte beim Polygonzug jeweils ein Punkt eingespart werden und eine
                        Einf¸hrung von Dec-Befehlen und Umsortierung von Programmzeilen spart
												zus‰tzlich Zeit}
{&TU29: Invert_Rectangle: Viele unnˆtige Variable eingespart}

{ *** Ende der ersten ‹berarbeitung Turtle *** }

{&TU30: Abstand_P_L:
        LotFussPunkt: Die sonst doch nicht benˆtigte Prozedur LotFussPunkt in Abstand_P_L integriert}
{&TU31: ---: Die Konstante MaximumVar wurde in ELEMENTE wohl, nicht jedoch in PAKGLOB verwendet, wo
						 eine eigene Konstante TVariabMax eingef¸hrt wurde. Es sollte jedoch nur eine derartige
             Konstante geben}
{&TU32: ---: Konstante Variable_MaxAnzahl wird auch in PAKOBJ benˆtigt, also in PAKCONST verschoben}
{&TU33: Zeichne_Feder: Die Fehlerabfrage aus &TU15 ist nun in TFeder.Diag in der ELEMENTE integriert}
{&TU34: PunktInVektorDoppelt: Neue Funktion zum Ermitteln, ob ein Vektor_Doppelt angeklickt wurde}
{&TU35: Zeichne_Pfeil_Mehrfach:
        GetPfeilMehrfachRgn: Neuer Typ Pfeil_Mehrfach mit SetPoints an den Seiten des Pfeilfuﬂes}
{&TU36: ---: Neuer Record f¸r den universelleren Typ VektorNeu}
{&TU37: ---: Neuer Record f¸r den Typ Pfeil_Mehrfach}
{&TU38: Zeichne_Pfeil_HalbeSpitze:
				GetPfeilHalbeSpitzeRgn: Einbinden der Zeichenroutinen f¸r die 3. Darstellungsart des
                                Breitpfeils}
{&TU39: ---: Einbinden eines neuen Breitpfeils mit verschiedenen Darstellungen}
{&TU40: Zeichne_PfeilM_MitEcke:
        Zeichne_PfeilM_HalbeSpitze:
        GetPfeilMMitEckeRgn:
        GetPfeilMHalbeSpitzeRgn: Einbindung neuer Routinen f¸r die Darstellung des Typs Pfeil/Mehrfach}
{&TU41: ---: Fehlerkorrektur: Alle neuen Werkzeugtypen hinten angef¸gt !!!}
{&TU42: Endkorrektur: Ausblenden der ¸berfl¸ssig eingebauten Objekte}
{&TU43: ---: Compilerschalter integriert und teilweise im Vergleich zu Elemente ge‰ndert}
{&TU44: ---: Darstellung von Vektor_Doppelt, Vektor_Schmal, Pfeil(M)_HalbeSpitze und PfeilM_MitEcke
						 geringf¸gig ver‰ndert}
{&TU45: Gummiband: Fehler im Malen des Gummibandes behoben}

{&TU46: Anpassung an Borland Pascal}
{&TU47: Breitpfeil korrigiert}
{&TU48: grauen Jogger als Bitmap eingebunden}

{%PK ƒnderungen im Rahmen des Reihenvektors}
{%PK6 neue PROCEDURE Zeichne_linie}
{%PK Procedure zeichne_Vektor um Parameter Breite erweitert}
{%PK Neue Procedure zeichne_Widerstandkette um Widerstandkette zu zeichnen}

{%PK Drei weitere Neue Funktionen}
{NurVarName(Var_Name:shortstring):string;
schneidet den Arrayzusatz einer Var-Bezeichnung ab}
{my_arctan(var x,y:real48): real48;
liefert den eindeutigen Winkel zwischen 0 <= alpha < 360 Grad}
{Function stutze_Winkel(phi:real48): real48;
rechnet einen beliebigen Winkel in den Bereich 0 <= alpha < 360 Grad um}

{%PK 20 neue Variable um LadeRoutinen auf altes Format umschalten zu kˆnnen}

unit msutils;

interface

uses wintypes, winprocs, forms, stdctrls, windows, sysutils, classes, dialogs, graphics, buttons, dcAvi;

type 
  tpoints = record
    x, y: Smallint;
  end;

  {%PK 20 neue Variable um LadeRoutinen umschalten zu kˆnnen}
var 
  Altes_Pakma_Format: Boolean;

var 
  aktuell_liniendicke, aktuell_linienmuster, temp_liniendicke, temp_linienmuster: Byte;{&SB102: neu}

  {&CK6:2 Bezeichner fÅr Resourcen nach PAKCONST verschoben}
const 
  entry = 20;
	{maximumvar = 20;}
  {Variable_MaxAnzahl = 20;} {&TU31: MaximumVar umbenannt und konsequenter angewandt}
  {&TU32: Nun in PAKCONST definiert ...}
  texthoehe = 20;
  textzeichenbreite = 10;
  anzahlbitmaps = 30;{&TU48: Start} {12}
  {&VU Phan + Gˆﬂwein: Neue Bitmap}
  PBitmaps: array[1..anzahlbitmaps] of PChar =
    ('FAHRRAD', 'FAHRRAD_KLEIN', 'AUTO1', 'AUTO2', 'LASTER', 'GEWICHT', 'WAGEN', 'KREIS', 'KREIS_GRUEN', 'AUTOBUS', 'JOGGER',
    'JOGGER_G', 'FAHRRAD_2', 'AUTO_G', 'AUTOBUS_G', 'FLUGZEUG', 'STIFT', 'KREIS_FR', 'JOGGER_LAUF', 'RAHMEN', 'BITMAP6', 'Rakete', 'Rakete2', 'Laster2',
    'lkw_klein', 'auto_klein', 'Bus_klein', 'Auto_pol', 'Rakete2k', 'BITMAP15');
  Bitmaphoehe: array[1..anzahlbitmaps] of Integer =
    (27,17,20,17,38,44,20,22,22,39,49,49,53,17,40,25,64,43,55,38,50,72,51,39,14,10,15,15,36,1);
  Bitmapbreite: array[1..anzahlbitmaps] of Integer =
    (53,30,69,68,70,30,42,22,22,72,16,16,53,72,72,52,140,43,30,64,72,32,21,72,20,19,20,23,42,1);{&TU48: Ende}
  Bitmap_breite = 72;
  Bitmap_hoehe = 72;

  cmaxitemlistitems = 1000;

type
  TVerb_typ = (fixiert, absolut, relativ, referenz, mitbewegen);

  TEd_Werkzeug = (ed_zeiger,
		ed_einfuegen,
    ed_ziehen,
    ed_ziehen_hor,
    ed_ziehen_ver,
    ed_ziehen_aro,
    ed_ziehen_alu,
    ed_gummiband,
    ed_nullpunkt,
    ed_rel_nullpunkt,
    ed_grafwaehlen,
		ed_verschieben,
		ed_zLinie,
		ed_zRechteck,

		ed_dreieck, {&SB99: neu}
		ed_Video,
		ed_PfeilNeu,

		ED_Vektor, {&TU42: Das ist der neue Vektortyp}
{ED_Vektor_Schmal,  {&TU11: Neuer Vektortyp
											ED_Vektor_Doppelt,  {&TU12: Neuer Vektortyp
											ED_Vektor_Neu, {&TU36:} {&TU42: Alle unnˆtig}
		ed_feder,
		ed_Widerstandkette, {%PK neuer Typ f¸r Widerstandkette}
		ed_bitmap,
		ed_kreis,
		ED_Pfeil, {&TU42: Das ist der neue Breitpfeil}
{ED_Pfeil_OhneEcke, {&TU19: Neuer Pfeiltyp
											ED_Pfeil_Neu, {&TU39:
											ED_Pfeil_Mehrfach, {&TU35:}
		ed_uhr,
		ed_text,
		ed_skala,
		ed_vektor_Reihe, {%Pk2:20 Erweiterung der Typs TEd_Werkzeug}
		ed_benutzer_bitmap, {&SB19: neu}

		{&SB7: hier neue Elemente einf¸gen}

		ed_ausgabe,
		ed_grossanzeige,
		ed_schieber, {&CK9}
		ed_graph,
		ed_zeigerinstrument,
		{&CK1:} ed_balken{... neues Werkzeug}

    {&SB7: hier neue Ausgaben einf¸gen}

    {&TU41:}
{                      ED_Vektor_Neu,
											ED_Pfeil_Neu,
											ED_Pfeil_Mehrfach});
  {&TU41: Ende}

  TBereichsart = (nichts, in_o, in_u, in_l, in_r, in_lo, in_ro, in_lu, in_ru);
  TGrossFormat = (NurZahl, BezZahl, BezZahlEinheit);
  TDateiname = array[0..80] of Char;
  TSkal_typ = (Bereich, Graph, WieX, nicht, Balken, Wiey);{&CK4: Balken ergÑnzt}
  {%PK neuer typ um genaues Rechnen bei Vektorketten zu ermˆglchen}
	TPointreal = record
    x, y: Real48;
  end;
  PEigenschaften = ^Teigenschaften;
  TEigenschaften = record
    xbez,
		ybez: String[entry];
		xfaktor,
    yfaktor: Real48;
    {Um Skalierung mit Bereichsgrenzen / Graph zu verbinden:}

    xskal: String[entry];
    xskaltyp: TSkal_typ;
    xgraphbez_x,
    xgraphbez_y: String[entry];
    xFenster: Smallint;

    yskal: String[entry];
    yskaltyp: TSkal_typ;
    ygraphbez_x,
    ygraphbez_y: String[entry];
    yFenster: Smallint;

  end;
  {%PK PEigenschaften f¸r Wektorkette}
  PEigenschaften_WK = ^TEigenschaften_WK;
  TEigenschaften_WK = record
    W_anzahl,
		l_breite,
    W_breite: Smallint;
    l_farbe,
    f_farbe: TcoloR;
    xbez,
    ybez: String[entry];
    f_l,
    xfaktor,
    yfaktor: Real48;
    {Um Skalierung mit Bereichsgrenzen / Graph zu verbinden:}

    xskal: String[entry];
    xskaltyp: TSkal_typ;
    xgraphbez_x,
    xgraphbez_y: String[entry];
    xFenster: Smallint;

    yskal: String[entry];
    yskaltyp: TSkal_typ;
    ygraphbez_x,
    ygraphbez_y: String[entry];
		yFenster: Smallint;

  end;

  PEigenschaften_Reihe = ^Teigenschaften_Reihe;
  TEigenschaften_Reihe = record
    xbez,
		ybez: String[entry];
    xfaktor,
    yfaktor: Real48;
    {zus‰tzlich f¸r Reihenelemente}
    Element_Anzahl: Smallint;
    Element_Anzahlbez: String[entry];
    Leitelement,
    Laufindexnummer: Byte;{der wievielte Index des Arrays}
    l_breite,
    L_SS_breite,
    L_FF_breite,
    res_vek_breite: Smallint;
    l_farbe,
    L_SS_farbe,
    L_FF_farbe,
    res_vek_farbe: TcoloR;
    L_SS,
    L_FF: Word;
    polar,
    vektorkette,
    winkel_summe,
    res_vek,
    Fuss,
    Spitze: Word;
    {Um Skalierung mit Bereichsgrenzen / Graph zu verbinden:}
    xskal: String[entry];
    xskaltyp: TSkal_typ;
    xgraphbez_x,
		xgraphbez_y: String[entry];
    xFenster: Smallint;

    yskal: String[entry];
    yskaltyp: TSkal_typ;
    ygraphbez_x,
    ygraphbez_y: String[entry];
    yFenster: Smallint;

	end;

  PGrossEigenRec = ^TGrossEigenRec;
  TGrossEigenRec = record
    variable: array[0..20] of Char;
    Feldgroesse,
    Nachkomma: Smallint;
    Einheit: array[0..10] of Char;
    Kommentar: array[0..50] of Char;
    FormatTyp: TGrossFormat;
  end;

  PSchieberEigenRec = ^TSchieberEigenRec;{&CK10}
  TSchieberEigenRec = record

    Schiebertyp: Smallint;
    horizontal: Boolean;
    linear: Boolean;
    grund_0: Boolean;
		Teilung: Smallint;
    varname: array[0..20] of Char;
    Kommentar: array[0..20] of Char;
    Einheit: array[0..12] of Char;
    minwert, maxwert: Real48;
  end;

  PPfeilEigen = ^TPfeilEigen;
  TPfeilEigen = record
    xbez,
    ybez: String[entry];
    brbez: String[entry];
    xfaktor,
    yfaktor,
    bf,
    editierbreite: Real48;
    Dreh_in_mitte: Boolean;
    laenge: Real48;
  end;
  {&TU39:}
  PPfeilNEigen = ^TPfeilNEigen;
  TPfeilNEigen = record
    xBez,
		yBez,
		BrBez: String[Entry];
    xFaktor,
    yFaktor,
    BF,
		Laenge: Real48;
    Dreh_In_Mitte: Boolean;
    Darst: Byte;
  end;

  {&TU36: Record f¸r den neuen Dialog TVektorN_Diag}
  PVektorNEigen = ^TVektorNEigen;
  TVektorNEigen = record
    xBez,
    yBez: String[Entry];
    xFaktor,
    yFaktor: Real48;
    Darst: Byte;
  end;
  {&TU36:}
  {&TU37: Record f¸r den neuen Dialog TPfeilM_Diag}
  PPfeilMEigen = ^TPfeilMEigen;
  TPfeilMEigen = record
    xBez,
    yBez,
    BrBez: String[Entry];
    xFaktor,
    yFaktor,
    BF,
    Laenge: Real48;
    Darst: Byte;{&TU40: Neue Variable}
  end;

	pitemlistx = ^titemlistx;
  titemlistx = array[0..cmaxitemlistitems - 1] of pointer;
  pcollectionx = ^tcollectionx;
  tcollectionx = object
    Count: Integer;
    Items: pItemlistX;
    constructor Init;
    destructor Done;
    procedure Insert(item: pointer);
    function At(index: Integer): pointer;
		procedure AtDelete(index: Integer);
		procedure AtInsert(index: Integer; item: pointer);
    function IndexOf(item: pointer): Integer;
    procedure FreeItem(item: pointer);
    procedure Delete(item: pointer);
    procedure Free(item: pointer);
    procedure FreeAll;
  end;

  pobjectx = ^tobjectx;
  tobjectx = object
    destructor done; virtual;
  end;

  {&TU37:}

var 
  f_schwarz,
	f_weiss,
  f_blau,
  f_rot,
  f_gruen,
  f_gelb,
  f_tuerkis,
  f_violett,
  f_fast_schwarz,
  f_keine: Longint;

{&CK2: Funktion 'truncieren' aus PAKGRAF hierher verschoben, damit sie
			 auch in PAKBALK verwendet werden kann}
function truncieren(a: Real48): Integer;
function trim(s: shortstring): String;
procedure datei_extension(filename: PChar; erweit: PChar);
procedure Punkt(x, y: Integer; var Punkt_: Tpoint);
procedure Rechteck(x1, y1, x2, y2: Integer; var Rechteck_: TRect);
function innerhalb_p(P: PPoint; rechteck: PRect): Boolean;
function innerhalb_r(R1, R2: PRect): Boolean;
procedure zeige_int(Fenster: Hwnd; titel: PChar; wert: Longint);
procedure grossbereich(B1, B2: TRect; var endb: Trect);
function Abstand_p_p(p1, p2: Tpoint): Real48;
procedure MinMax(Wert1, Wert2: Integer; var Min, Max: Integer);{&TU8: Neue Prozedur}
  {PROCEDURE LotFussPunkt(g1,g2,Punkt : TPoint;var FussPunkt : TPoint);} {&TU8: Neue Prozedure}{&TU30:}
function Abstand_p_l(DC: HDC; g1, g2, Punkt: Tpoint): Real48;
procedure Gummiband(DC: HDC; p1, p2, altep: TPoint);
	{%PK6 neue PROCEDURE Zeichne_linie}
procedure Zeichne_linie(DC: HDC; p1, p2: Tpoint; breite: Integer; farbe: TcoloR);
	{%PK zeichne_Vektor um Parameter Briete erweitert}
procedure zeichne_vektor(DC: HDC; p1, p2: Tpoint; breite: Integer; farbe: TcoloR; Fuss, Spitze: Boolean);
  {PROCEDURE zeichne_vektor(DC :HDC;p1,p2 : Tpoint;farbe : TcoloR);}
procedure Zeichne_Vektor_Schmal(DC: HDC; P1, P2: TPoint; Farbe: TcoloR);{&TU11: Neuer Typ vektor_schmal}
procedure Zeichne_Vektor_Doppelt(DC: HDC; P1, P2: TPoint; L_Farbe, F_Farbe: TcoloR);{&TU12: Neuer Typ vektor_doppelt}
function GetVektorDoppeltRgn(P1, P2: TPoint): HRgn;{&TU34: Exportieren}
procedure zeichne_feder(DC: HDC; p1, p2: Tpoint; federbreite: Integer; anzahl_f: Integer; farbe: TcoloR);
  {%PK Neue Procedure um Widerstandkette zu zeichnen}
procedure zeichne_Widerstandkette(DC: HDC; p1, p2: Tpoint; l_breite, W_breite, W_laenge,
  W_anzahl: Integer; W_posx, W_posy: Real48; l_farbe, f_farbe: TcoloR);
procedure zeichne_bitmap(DC: HDC; position1: TPoint; Nummer: Integer; modus: Boolean; bitmapptr: pointer);{&SB11: ge‰ndert}
procedure zeichne_kreis(DC: HDC; position1, position2: Tpoint; l_farbe, f_farbe: TcoloR);
procedure zeichne_Uhr(DC: HDC; position1, position2: Tpoint; l_farbe, f_farbe: TcoloR; r: Integer);
procedure zeichne_pfeilNeu(DC: HDC; p1, p2: TPoint; Width, length: Real48; FesteLaenge: Boolean;
	drehpunkt: Boolean; l_farbe, f_farbe: TcoloR);
procedure zeichne_pfeil(DC: HDC; p1, p2: TPoint; Width, length: Real48;
  drehpunkt: Boolean; l_farbe, f_farbe: TcoloR);
procedure zeichne_pfeil_ohneEcke(DC: HDC; P1, P2: TPoint; Breite, Laenge: Real48;
  Drehpunkt: Boolean; L_Farbe, F_Farbe: TcoloR);{&TU19: Neuer Typ pfeil_ohneEcke}
procedure Zeichne_Pfeil_HalbeSpitze(DC: HDC; P1, P2: TPoint; Breite, Laenge: Real48;
  Drehpunkt: Boolean; L_Farbe, F_Farbe: TcoloR);{&TU38:}
procedure Zeichne_Pfeil_Mehrfach(DC: HDC; P1, P2: TPoint; Laenge: Real48; L_Farbe, F_Farbe: TcoloR);{&TU35:}
procedure Zeichne_PfeilM_MitEcke(DC: HDC; P1, P2: TPoint; Laenge: Real48; L_Farbe, F_Farbe: TcoloR);{&TU40:}
procedure Zeichne_PfeilM_HalbeSpitze(DC: HDC; P1, P2: TPoint; Laenge: Real48; L_Farbe, F_Farbe: TcoloR);{&TU40:}
function GetPfeilNeuRegion(p1, p2: TPoint; drehpunkt: Boolean; Width, length: Real48; FesteLaenge: Boolean): HRgn;
function GetPfeilRegion(p1, p2: TPoint; drehpunkt: Boolean; Width, length: Real48): HRgn;
function GetPfeilOhneEckeRegion(P1, P2: TPoint; Drehpunkt: Boolean; Breite, Laenge: Real48): HRgn;
function GetPfeilHalbeSpitzeRgn(P1, P2: TPoint; Drehpunkt: Boolean; Breite, Laenge: Real48): HRgn;{&TU38:}
function GetPfeilMehrfachRgn(P1, P2: TPoint; Laenge: Real48): HRgn;{&TU35:}
function GetPfeilMMitEckeRgn(P1, P2: TPoint; Laenge: Real48): HRgn;{&TU40:}
function GetPfeilMHalbeSpitzeRgn(P1, P2: TPoint; Laenge: Real48): HRgn;{&TU40:}
function zeichne_text_pt(DC: HDC; position: Tpoint; Text: PChar; l_farbe: TcoloR;
  hoehe: Integer; flags: Word; dick: Boolean): Longint;{&SB2: ge‰ndert}
procedure zeichne_text(DC: HDC; position: Tpoint; Text: PChar; l_farbe: TcoloR);
procedure zeichne_zahl(DC: HDC; startpos, endpos: TPoint; wert: Real48; l_farbe: TcoloR;
  var breite: Integer; art: TGrossEigenRec; var derStiftRec: TLogFont;
  var DieZahlPos: TPoint);
procedure Zeichne_Zahl_Schnell(DC: HDC; wert: Real48; Ort: Tpoint;
  art: TGrossEigenRec; l_farbe: TcoloR; EinStift: HPen);
procedure Zeichne_Rahmen(DC: HDC; x1, y1, x2, y2, modus: Integer; farbe: TcoloR);
function pruefe_bereich(Punkt: Tpoint; x1, y1, x2, y2: Integer): TBereichsArt;
procedure Invert_Rectangle(DC: HDC; pos1, pos2: TPoint);
  {%PK5:neu}
function NurVarName(Var_Name: shortstring): shortstring;
function gross(Text: shortstring): shortstring;
function klein(Text: shortstring): shortstring;
function my_arctan(var x, y: Real48): Real48;
function stutze_Winkel(phi: Real48): Real48;

function minimum(z1, z2: Longint): Longint;{&SB1: ge‰ndert}

function realStr(w: Real48): shortstring;{&CK11a}

function vali(ntext: shortstring): Longint;{&SB2: neu}

function valr(ntext: shortstring): Real48;{&SB75: neu}

function roundup(dividend, divisor: Real48): Longint;{&SB7: neu}
function teilbar(nzahl, nteiler: Real48): Boolean;
function stri(z: Longint): shortstring;
function strr(z: extended; fp: Shortint): shortstring;

function rechtecke_ueberlappen(r1, r2: trect): Boolean;{&SB1: neu}
function maximum(z1, z2: Longint): Longint;

procedure moveto(dc: hdc; x, y: Integer);

procedure setfarbe(ein: tcombobox; farbe: TcoloR);
procedure setfarbe_andere(ein: tcombobox; farbe: TcoloR);
function getfarbe(ItemIndex: Integer): TcoloR;
function getfarbnrstring(nfarbe: String): Byte;
function getfarbnr(nfarbe: TcoloR): Byte;
function isnewitem(ein: tcombobox; item: shortstring): Boolean;
function getitemnr(ein: tcombobox; item: shortstring): Longint;
procedure selectitem(ein: tcombobox; item: shortstring);
function getonlyvarname(Name: shortstring): shortstring;
function getonlyvararray(Name: shortstring): shortstring;
function getonlyarraynumber(Name: shortstring): Longint;

function s2l(punkt: tpoints): tpoint;
function l2s(punkt: tpoint): tpoints;
function wertx(teiler, Text: shortstring; x: Byte): shortstring;

function get16bithandle(nhandle: Longint): Word;

procedure zeichne_bitmap_transparent(dc: hdc; left, top: Integer; bitmap: tbitmap; transparent_farbe: TcoloR);

procedure zeichne_farbe_glyph(knopf: tspeedbutton; farbe: TcoloR);
function zeichne_outlinedtext_pt(DC: HDC; position: Tpoint; Text: PChar; l_farbe, outline_farbe: TcoloR;
	hoehe: Integer; flags: Word; dick: Boolean): Longint;
function getElementTypName(typ: ted_werkzeug): String;
function getElementTypNameFromElement(element: pointer): String;
function getverbindungsTypName(typ: tverb_typ): String;
function getxbezfromgraph(graph: String): String;
function getybezfromgraph(graph: String): String;
function booleantostring(wert: Boolean): String;
function stringtoboolean(wert: String): Boolean;
function get4bitcolor(color: Integer): tcolor;
function addZero(text: String): String;
function signum(x: extended): integer;

implementation

uses fpakout, pakmain, elemente, pakconst;

const
  fuss_breite = 5;
  Vektor_Doppelt_Breite = 2;{&TU12: Abstand der beiden L‰ngslinien des breiteren Vektors}{&TU44:}
  Vektor_Doppelt_Fuss_Faktor = 3;{&TU12: Fuﬂ 3-mal so breit wie Linienabstand}
  Feder_Stiel = 5;{&TU15: Der Feder einen kleinen Ansatz ...}
  Pfeil_SpitzenLaenge = 0.2;{&TU19: Auch Grundlage von Pfeil_OhneEcke (!)}
  Pfeil_SpitzenBreite = 0.3;{&TU17: Der ‹bersichtlichkeit wegen in Konst's verwandelt und aus
                                          Zeichne_Pfeil hierher verschoben}
  Text_Hoehe = 25;{&TU22: Aus Zeichne_Text hierher verschoben}
  Rahmen_Breite = 3;{&TU27: Aus Zeichne-Rahmen hierher verschoben und umbenannt}
  Rahmen_EckenLaenge = 15;{&TU27: dito}
  Vektor_Schmal_SpitzenBreite = 3;{&TU44:}

{&CK2: Funktion 'truncieren' aus PAKGRAF hierher verschoben, damit sie
       auch in PAKBALK verwendet werden kann}

function truncieren(a: Real48): Integer;
begin
  {$R-}
  if a > 1e9 then truncieren := 32000
  else if a < -1e9 then truncieren := -32000
  else if abs(a) < 0.000000001 then truncieren := 0
  else truncieren := trunc(a);
  {$R+}
end;

function trim(s: shortstring): String;
begin
{&CK3: While-Schleifen nur bedingt ausfÅhren, da gewisse Nullstrings zu
       Absturz fÅhren kînnen!
			 spÑtere Einsicht: Absturz passierte trotzdem. énderung war insofern
       unnîtig. Ich halte sie trotzdem fÅr sinnvoll.}
  {&TU5: Hier sollte man den Compilerschalter Kurzschluﬂ f¸r die If-Auswertung unbedingt nutzen, also ...}
{  if length(s)>0 then
    begin}
  while (length(s) > 0) and (s[1] = ' ') do s := COPY(s, 2,255);{&TU1: Habe length(s)-1 durch 255 ersetzt, geht schneller ...}
  while (length(s) > 0) and (s[length(s)] = ' ') do s := COPY(s, 1,length(s) - 1);
  {    end;}
  trim := s;
end;

procedure datei_extension(filename: PChar; erweit: PChar);
var{temp : shortstring;} {&TU7: Nicht benˆtigte Variable temp auskommentiert}
  position: PChar;
begin
  position := strpos(filename, '.');
  if position = NIL then
  begin
    strcat(filename, erweit)
  end
  else
  begin
    {&TU4: Variable Anzahl durch direkte Ersetzung gespart}
    strlcopy(filename, filename, position - filename + 1);
    strcat(filename, erweit)
  end;
end;

procedure Punkt(x, y: Integer; var Punkt_: Tpoint);
begin{Punkt}
  Punkt_.x := x;
  Punkt_.y := y;
end;{Punkt}

procedure Rechteck(x1, y1, x2, y2: Integer; var Rechteck_: TRect);
begin{Rechteck}
  if x1 < x2 then
  begin
    Rechteck_.left := x1;
		Rechteck_.right := x2;
  end
	else
  begin
    Rechteck_.left := x2;
    Rechteck_.right := x1;
  end;
  if y1 < y2 then
  begin
    Rechteck_.top := y1;
    Rechteck_.bottom := y2;
  end
  else
  begin
    Rechteck_.top := y2;
    Rechteck_.bottom := y1;
  end;
end;{Rechteck}

function innerhalb_p(P: PPoint; rechteck: PRect): Boolean;
begin{innerhalb_p}
  if (P^.x >= rechteck^.left) and {&TU2: Hier die Zuweisung innerhalb_p:=False gestrichen}
    (P^.x <= rechteck^.right) and
    (P^.y >= rechteck^.top) and
    (P^.y <= rechteck^.bottom) then innerhalb_p := True
  else innerhalb_p := False;{&TU2: Eine sichere Zuweisung gespart durch neuen else-Zweig}
end;{innerhalb_p}


function innerhalb_r(R1, R2: PRect): Boolean;
  {var links_oben, rechts_unten : Tpoint;}
begin{innerhalb_r}
{  innerhalb_r := false;
  Punkt(R1^.left,R1^.top,links_oben);
  Punkt(R1^.right,R1^.bottom,rechts_unten);
  if innerhalb_p(@links_oben,R2) and innerhalb_p(@rechts_unten,R2) then
     innerhalb_r := true;}

  {&TU3: Diese Routine durch folgende schnellere ersetzt:}

  if (R1^.left >= R2^.left) and
    (R1^.right <= R2^.right) and
    (R1^.top >= R2^.top) and
    (R1^.bottom <= R2^.bottom) then innerhalb_r := True
  else innerhalb_r := False;
end;{innerhalb_r}

procedure zeige_int(Fenster: Hwnd; titel: PChar; wert: Longint);
var
  te: array[0..15] of Char;
  ts: shortstring;
begin
  str(wert, ts);
  messagedlg(ts, mtInformation, [mbOK], 0);
end;

procedure grossbereich(B1, B2: TRect; var endb: Trect);
begin{grossbereich}
  if b1.left < b2.left then endb.left := b1.left 
  else endb.left := b2.left;
  if b1.right > b2.right then endb.right := b1.right 
  else endb.right := b2.right;
  if b1.top < b2.top then endb.top := b1.top 
  else endb.top := b2.top;
  if b1.bottom > b2.bottom then endb.bottom := b1.bottom 
  else endb.bottom := b2.bottom;
end;{grossbereich}

{&TU13: ƒnderungen TU6 r¸ckg‰ngig gemacht, Variablen sind zur Typumwandlung nˆtig !!!}
function Abstand_P_P(P1, P2: TPoint): Real48;
var
  d_x,
  d_y: Real48;{&TU6: Zwei Variablen d_x und d_y erspart, gecancelt am 7.4.}
begin
  d_x := P1.x - P2.x;
  d_y := P1.y - P2.y;
  Abstand_P_P := Sqrt(Sqr(d_x) + Sqr(d_y));
end;

{&TU8: Und noch eine neue Prozedur, demn‰chst in MCode}
procedure MinMax(Wert1, Wert2: Integer; var Min, Max: Integer);
begin
  if Wert1 > Wert2 then
  begin
    Min := Wert2;
    Max := Wert1;
  end 
  else
  begin
    Min := Wert1;
    Max := Wert2;
  end;
end;

{&TU8: Neue Prozedur LotFussPunkt eingef¸gt}{&TU30: und in Abstand_P_L integriert}

function Abstand_p_l(DC: HDC; g1, g2, Punkt: Tpoint): Real48;
var{hypo,
    n_x,
    n_y,                    Kommentar: x- und y-Koord. des Normalenrichtungsvektors
    l_x,                    Kommentar: x- und y-Koord. des senkrechten Vektors     
    l_y,
    alpha,
    beta  : real48;
    lotpunkt : tpoint;
    lot_x,lot_y: integer;            Kommentar: Koord. Lotfuﬂpunkt}
  m, m_hoch_2: Real48;
  mini, maxi: Integer;
  FussPunkt: TPoint;
begin
  {&TU8: Folgende LotFussPunkt-Berechnung durch schnellere ersetzt}

{  if g1.x = g2.x then
  begin Kommentar: vertikal
    lot_x := g1.x;
    lot_y := punkt.y;
   end  Kommentar: vertikal
  else
  if g1.y = g2.y then
  begin Kommentar: horizontal
     lot_x := punkt.x;
     lot_y := g1.y;
  end  Kommentar: horizontal
  else
  Kommentar: ********************
  begin Kommentar: schief
	 Kommentar: Dieser Teil berechnet den Lotfuﬂpunkt, Einsatz auch f¸r Orthogonal-Funktion !
   hypo := sqrt( abs (sqr((g2.x - g1.x)) + sqr((g2.y-g1.y)) ));
   n_x := (g2.x - g1.x)/hypo;    Kommentar: Normalenvektor der Gerade 
   n_y := (g2.y - g1.y)/hypo;
   l_x := 1;                     Kommentar: Richtungsvektor der Lotgerade,¸ber SKP
	 l_y := -(n_x / n_y);

   beta :=- (g1.x*n_y - g1.y*n_x+n_x*punkt.y-n_y*punkt.x)/(l_y*n_x - l_x*n_y);
   alpha := (l_x*beta - g1.x + punkt.x)/n_x;
   lot_x := round(g1.x + alpha * n_x);
   lot_y := round(g1.y + alpha * n_y);
  end;  Kommentar: schief

    Kommentar: Jetzt muﬂ gepr¸ft werden, ob der Lotfuﬂpunkt ¸berhaupt auf der Geraden liegt: 
    Kommentar: Pr¸fe x-Koordinate :
    if ( (lot_x < g1.x) and (g1.x <= g2.x) )
    then
    begin
      lot_x := g1.x;
		end
    else
    if ( (lot_x < g2.x) and (g2.x <= g1.x) )
    then
    begin
      lot_x := g2.x;
    end
    else
    if ( (lot_x > g1.x) and (g1.x >= g2.x) )
    then
    begin
      lot_x := g1.x;
    end
    else
    if ( (lot_x > g2.x) and (g2.x >= g1.x) )
    then
    begin
      lot_x := g2.x;
		end;

    Kommentar: Pr¸fe y-Koordinate : 
    if ( (lot_y < g1.y) and (g1.y <= g2.y) )
    then
		begin
      lot_y := g1.y;
    end
    else
    if ( (lot_y < g2.y) and (g2.y <= g1.y) )
    then
    begin
      lot_y := g2.y;
    end
    else
    if ( (lot_y > g1.y) and (g1.y >= g2.y) )
    then
    begin
      lot_y := g1.y;
		end
    else
    if ( (lot_y > g2.y) and (g2.y >= g1.y) )
    then
    begin
      lot_y := g2.y;
    end;

   Kommentar:  ************ Ende der Pr¸fung, ob Lotfuﬂpunkt auf der Geraden liegt

  lotpunkt.x := lot_x;
  lotpunkt.y := lot_y;}

  {&TU8: ersetzt wurde abst_p_p(lotpkt,pkt) durch folgendes}
  {LotFussPunkt(g1,g2,Punkt,LotFuss);}

  {&TU30: Prozedur LotFussPunkt eingef¸gt}

  if g1.x = g2.x then
  {Hier ist g1g2 senkrecht, also m wie unten nicht definiert}
  begin
    FussPunkt.x := g1.x;

    MinMax(g1.y, g2.y, mini, maxi);{Strecke (!!!)}
    if Punkt.y < mini then FussPunkt.y := mini 
    else if Punkt.y > maxi then FussPunkt.y := maxi 
    else FussPunkt.y := Punkt.y;
  end 
  else if g1.y = g2.y then
  {Fall waagrecht wurde, da er oft auftritt, aus Tempogr¸nden erhalten}
  begin
    MinMax(g1.x, g2.x, mini, maxi);{Strecke (!!!)}
    if Punkt.x < mini then FussPunkt.x := mini 
    else if Punkt.x > maxi then FussPunkt.x := maxi 
    else FussPunkt.x := Punkt.x;

    FussPunkt.y := g1.y;
  end 
  else
  begin{Fall schief}

    m := (g2.y - g1.y) / (g2.x - g1.x);
    m_hoch_2 := m * m;
    FussPunkt.x := Round((Punkt.x + m_hoch_2 * g2.x + m * (Punkt.y - g2.y)) / (1 + m_hoch_2));
    FussPunkt.y := Round((g2.y + m_hoch_2 * Punkt.y + m * (Punkt.x - g2.x)) / (1 + m_hoch_2));

    MinMax(g1.x, g2.x, mini, maxi);{Strecke(!!!)}
    if FussPunkt.x < mini then FussPunkt.x := mini 
    else if FussPunkt.x > maxi then FussPunkt.x := maxi;
    MinMax(g1.y, g2.y, mini, maxi);
    if FussPunkt.y < mini then FussPunkt.y := mini 
    else if FussPunkt.y > maxi then FussPunkt.y := maxi;
  end;

  abstand_p_l := abstand_p_p(FussPunkt, Punkt);

  { Hier kann die Verbindungsgerade Lotfuﬂpunkt / Punkt gezeichnet werden :}
{   moveto(DC,g1.x,g1.y);
   lineto(DC,g2.x,g2.y);
   moveto(DC,punkt.x,punkt.y);
   lineto(DC,lot_x,lot_y);}

{&TU8: Letzte Zeile w¸rde nun korrekt lauten:
  lineto(DC,LotFuss.x,LotFuss.y);}
end;{ abstand_p_l}


procedure Gummiband(DC: HDC; p1, p2, altep: TPoint);
begin
  {&TU45: Hier eine ¸berfl¸ssige Fehlerpr¸fung gestrichen}
  Invert_Rectangle(DC, p1, altep);
  Invert_Rectangle(DC, p1, p2);
end;

{%PK6 neue PROCEDURE Zeichne_linie}
procedure Zeichne_linie(DC: HDC; p1, p2: Tpoint; breite: Integer; farbe: TcoloR);
var
  stift, alterstift: hpen;
  NewRop,
  saverop: Integer;
begin{Zeichne_Linie}
  {  if not((p1.x=p2.x) and (p1.y=p2.y)) then}
  begin
    stift := createpen(temp_linienmuster, breite, farbe);{&SB102: ge‰ndert}

    alterstift := selectobject(DC, stift);
    {  NewRop := r2_notxorpen;} {Die auskommentierten Zeilen ermˆglichen Zeichnen im XOR-Stil}
    {  Saverop := setrop2(DC,NewROP);}
    moveto(DC, p1.x, p1.y);
    lineto(DC, p2.x, p2.y);
    lineto(DC, p2.x, p2.y);
    {  SetRop2(DC,SaveRop);}
    selectobject(DC, alterstift);
    deleteobject(Stift);
  end;
end;{Zeichne_linie}

{%PK Zeichne_Vektor um Parameter Breite erweitert}
procedure zeichne_vektor(DC: HDC; p1, p2: Tpoint; breite: Integer; farbe: TcoloR; Fuss, Spitze: Boolean);
  {PROCEDURE zeichne_vektor(DC :HDC;p1,p2 : Tpoint;farbe : TcoloR);}
var 
  stift, alterstift: hpen;
  n_x,
  n_y,
{    l_x,
    l_y,
		lot_laenge,}
  hypo: Real48;
  n_x_int,
  n_y_int: Integer;{&TU9: Diese Variablen sparen viele Round's}
begin{Zeichne_vektor}
  {%PK Parameter breite kommt zur Geltung}

  if temp_liniendicke = 0 then stift := createpen(ps_null, 1,farbe){&SB122: ge‰ndert}
  else stift := createpen(temp_linienmuster, temp_liniendicke, farbe);

  {  stift := createpen(ps_solid,2,farbe);}
  alterstift := selectobject(DC, stift);
  if not ((p1.x = p2.x) and (p1.y = p2.y)) then
  begin
    moveto(DC, p1.x, p1.y);
    lineto(DC, p2.x, p2.y);
    lineto(DC, p2.x, p2.y);
    { line(DC,p1.x,p1.y,p2.x,p2.y);}
  end;
  if Fuss or Spitze then
  begin
    {Dieser Teil berechnet das Lot}
{&TU14: Falls beide Punkte gleich sind, wird p1.x=p2.x durchlaufen, was keinen Fehler hervorruft:
				Der Pfeil wird halt senkrecht gezeichnet}
{if not((p1.x = p2.x) and (p1.y = p2.y) ) then
  begin }{Fuﬂ und Spitze zeichnen}
    if p1.x = p2.x then
    {&TU10: Schˆnheitsoperation: Klammern gelˆscht}
    begin{ Fuﬂ waagrecht }
{    l_y := 0;
    l_x := 1;}
      n_x_int := 0;{&TU9: Hier die neuen Variablen}
      if p2.y < p1.y then n_y_int := -fuss_breite 
      else n_y_int := fuss_breite;
    end
    { Fuﬂ waagrecht }
    else if p1.y = p2.y then
    {&TU10: Klammern gelˆscht}
    begin{ Fuﬂ senkreckt }
{    l_x := 0;
    l_y := 1;}
      n_y_int := 0;
      if p2.x < p1.x then n_x_int := -fuss_breite 
      else n_x_int := fuss_breite;
    end
    { Fuﬂ senkrecht }
    else
    begin{ Fuﬂ schief }
      n_x := (p2.x - p1.x);{(Normalen) Nein(!), Richtungsvektor der Geraden }
      n_y := (p2.y - p1.y);
      hypo := sqrt(sqr(n_x) + sqr(n_y));
      {&TU9: Mit den neuen Variablen und gleich mit fuss_breite multipliziert ...}
      n_x_int := Round(fuss_breite * n_x / hypo);
      n_y_int := Round(fuss_breite * n_y / hypo);
      {&TU9: Der n‰chste Teil war nun ¸berfl¸ssig}
{l_x := 1;        Kommentar: Richtungsvektor der Lotgerade,¸ber SKP
   l_y := -(n_x/n_y);
   lot_laenge := sqrt(sqr(l_x)+sqr(l_y));
   l_x := l_x / lot_laenge;
	 l_y := l_y / lot_laenge;}
    end;{ Fuﬂ schief }

{  l_x := l_x * fuss_breite;
  l_y := l_y * fuss_breite;
	n_x := n_x * fuss_breite;
  n_y := n_y * fuss_breite;}
    if Fuss then
    {%PK Fuss nur zeichnen wenn gew¸nscht}
    begin
      moveto(DC, p1.x - n_y_int, p1.y + n_x_int);{&TU9: Hier die Round's entfernt, n‰chste 6 Programmzeilen}
      lineto(DC, p1.x + n_y_int, p1.y - n_x_int);{&TU9: Auﬂerdem alle l_. durch n_. ausgedr¸ckt}
    end;
    if Spitze then
    begin
      {Spitze zeichnen:}
      moveto(DC, p2.x - n_y_int - n_x_int, p2.y + n_x_int - n_y_int);
      lineto(DC, p2.x, p2.y);
      moveto(DC, p2.x + n_y_int - n_x_int, p2.y - n_x_int - n_y_int);
      lineto(DC, p2.x, p2.y);
    end;
  end;{Fuﬂ und Spitze zeichnen}
  selectobject(DC, alterstift);
  deleteobject(Stift);
end;{Zeichne_vektor}

{&TU11: Integration von Typ vektor_schmal}
procedure Zeichne_Vektor_Schmal(DC: HDC; P1, P2: TPoint; Farbe: TcoloR);
var
  Stift, AlterStift: HPen;
  R_Vektor_x,
  R_Vektor_y,
  R_Vektor_Laenge: Real48;
  R_Vektor_x_Int,
  R_Vektor_y_Int: Integer;
begin{Zeichne_vektor_schmal}

  stift := createpen(temp_linienmuster, temp_liniendicke, farbe);{&SB102: ge‰ndert}

  AlterStift := SelectObject(DC, Stift);
  MoveTo(DC, P1.x, P1.y);
  LineTo(DC, P2.x, P2.y);
  LineTo(DC, P2.x, P2.y);

  {Dieser Teil berechnet das Lot}

  {Spitze zeichnen}
  if P1.x = P2.x then
  begin{ Spitze 'waagrecht' }
    R_Vektor_x_Int := 0;
    if P2.y < P1.y then R_Vektor_y_Int := -Vektor_Schmal_SpitzenBreite 
    else {&TU44:}
      R_Vektor_y_Int := Vektor_Schmal_SpitzenBreite;
  end 
  else if P1.y = P2.y then
  begin{ Spitze 'senkreckt' }
    R_Vektor_y_Int := 0;
    if P2.x < P1.x then R_Vektor_x_Int := -Vektor_Schmal_SpitzenBreite 
    else {&TU44:}
      R_Vektor_x_Int := Vektor_Schmal_SpitzenBreite;
  end 
  else
  begin{ Spitze 'schief' }
    R_Vektor_x := (P2.x - P1.x);{Richtungsvektor der Geraden }
    R_Vektor_y := (P2.y - P1.y);
    R_Vektor_Laenge := Sqrt(Sqr(R_Vektor_x) + Sqr(R_Vektor_y));
    R_Vektor_x_Int := Round(Vektor_Schmal_SpitzenBreite * R_Vektor_x / R_Vektor_Laenge);{&TU44:}
    R_Vektor_y_Int := Round(Vektor_Schmal_SpitzenBreite * R_Vektor_y / R_Vektor_Laenge);{&TU44:}
  end;

  MoveTo(DC, P2.x - R_Vektor_y_Int - R_Vektor_x_Int, P2.y + R_Vektor_x_Int - R_Vektor_y_Int);
  LineTo(DC, P2.x, P2.y);
  MoveTo(DC, P2.x + R_Vektor_y_Int - R_Vektor_x_Int, P2.y - R_Vektor_x_Int - R_Vektor_y_Int);
  LineTo(DC, P2.x, P2.y);

  SelectObject(DC, AlterStift);
  DeleteObject(Stift);
end;{Zeichne_vektor_schmal}

{&TU12: Integration von Typ vektor_doppelt}
procedure Zeichne_Vektor_Doppelt(DC: HDC; P1, P2: TPoint; L_Farbe, F_Farbe: TcoloR);
var
  Stift, AlterStift: HPen;
  Pinsel, AlterPinsel: HBrush;
  LogPinsel: TLogBrush;
  R_Vektor_x,
  R_Vektor_y,
  R_Vektor_Laenge: Real48;
  R_Vektor_x_Int,
  R_Vektor_y_Int,
  R_Vektor_x_Mal_Fakt,
  R_Vektor_y_Mal_Fakt: Real48;{Integer;}
  Punkt: array[0..8] of TPoint;
begin{Zeichne_vektor_doppelt}

  stift := createpen(temp_linienmuster, temp_liniendicke, l_farbe);{&SB102: ge‰ndert}
  if f_farbe = f_keine then logpinsel.lbstyle := bs_null 
  else logpinsel.lbstyle := bs_solid;

  AlterStift := SelectObject(DC, Stift);
  logpinsel.lbcolor := f_farbe;
  Pinsel := CreateBrushIndirect(LogPinsel);
  AlterPinsel := SelectObject(DC, Pinsel);

  {Dieser Teil berechnet das Lot}

  {Fuﬂ und Spitze zeichnen}
  if P1.x = P2.x then
  begin{ Fuﬂ waagrecht }
    R_Vektor_x_Int := 0;
    R_Vektor_y_Int := Vektor_Doppelt_Breite;
    if P2.y < P1.y then R_Vektor_y_Int := -Vektor_Doppelt_Breite;
  end 
  else if P1.y = P2.y then
  begin{ Fuﬂ senkreckt }
    R_Vektor_x_Int := Vektor_Doppelt_Breite;
    R_Vektor_y_Int := 0;
    if P2.x < P1.x then R_Vektor_x_Int := -Vektor_Doppelt_Breite;
  end 
  else
  begin{ Fuﬂ schief }
    R_Vektor_x := (P2.x - P1.x);{Richtungsvektor der Geraden }
    R_Vektor_y := (P2.y - P1.y);
    R_Vektor_Laenge := Sqrt(Sqr(R_Vektor_x) + Sqr(R_Vektor_y));
{    R_Vektor_x_Int := Round(Vektor_Doppelt_Breite * R_Vektor_x / R_Vektor_Laenge);
    R_Vektor_y_Int := Round(Vektor_Doppelt_Breite * R_Vektor_y / R_Vektor_Laenge);}
    R_Vektor_x_Int := (Vektor_Doppelt_Breite * R_Vektor_x / R_Vektor_Laenge);
    R_Vektor_y_Int := (Vektor_Doppelt_Breite * R_Vektor_y / R_Vektor_Laenge);
  end;

  R_Vektor_x_Mal_Fakt := R_Vektor_x_Int * Vektor_Doppelt_Fuss_Faktor;
  R_Vektor_y_Mal_Fakt := R_Vektor_y_Int * Vektor_Doppelt_Fuss_Faktor;

  {Definition des Pfeils mittels Polygonpunkten }

{ Punkt[0].x := P1.x - R_Vektor_y_Mal_Fakt;
 Punkt[0].y := P1.y + R_Vektor_x_Mal_Fakt;
 Punkt[1].x := P1.x + R_Vektor_y_Mal_Fakt;
 Punkt[1].y := P1.y - R_Vektor_x_Mal_Fakt;
 Punkt[2].x := P1.x + R_Vektor_y_Int;
 Punkt[2].y := P1.y - R_Vektor_x_Int;
 Punkt[3].x := P2.x + R_Vektor_y_Int - R_Vektor_x_Int;
 Punkt[3].y := P2.y - R_Vektor_x_Int - R_Vektor_y_Int;
 Punkt[4].x := P2.x + R_Vektor_y_Mal_Fakt - R_Vektor_x_Mal_Fakt;
 Punkt[4].y := P2.y - R_Vektor_x_Mal_Fakt - R_Vektor_y_Mal_Fakt;
 Punkt[5].x := P2.x;
 Punkt[5].y := P2.y;
 Punkt[6].x := P2.x - R_Vektor_y_Mal_Fakt - R_Vektor_x_Mal_Fakt;
 Punkt[6].y := P2.y + R_Vektor_x_Mal_Fakt - R_Vektor_y_Mal_Fakt;
 Punkt[7].x := P2.x - R_Vektor_y_Int - R_Vektor_x_Int;
 Punkt[7].y := P2.y + R_Vektor_x_Int - R_Vektor_y_Int;
 Punkt[8].x := P1.x - R_Vektor_y_Int;
 Punkt[8].y := P1.y + R_Vektor_x_Int;}

  Punkt[0].x := round(P1.x - R_Vektor_y_Mal_Fakt);
  Punkt[0].y := round(P1.y + R_Vektor_x_Mal_Fakt);
  Punkt[1].x := round(P1.x + R_Vektor_y_Mal_Fakt);
  Punkt[1].y := round(P1.y - R_Vektor_x_Mal_Fakt);
  Punkt[2].x := {round(}P1.x + round(R_Vektor_y_Int);
  Punkt[2].y := {round(}P1.y - round(R_Vektor_x_Int);
  Punkt[3].x := round(P2.x + R_Vektor_y_Int - R_Vektor_x_Int);
  Punkt[3].y := round(P2.y - R_Vektor_x_Int - R_Vektor_y_Int);
  Punkt[4].x := round(P2.x + R_Vektor_y_Mal_Fakt - R_Vektor_x_Mal_Fakt);
  Punkt[4].y := round(P2.y - R_Vektor_x_Mal_Fakt - R_Vektor_y_Mal_Fakt);
  Punkt[5].x := P2.x;
  Punkt[5].y := P2.y;
  Punkt[6].x := round(P2.x - R_Vektor_y_Mal_Fakt - R_Vektor_x_Mal_Fakt);
  Punkt[6].y := round(P2.y + R_Vektor_x_Mal_Fakt - R_Vektor_y_Mal_Fakt);
  Punkt[7].x := round(P2.x - R_Vektor_y_Int - R_Vektor_x_Int);
  Punkt[7].y := round(P2.y + R_Vektor_x_Int - R_Vektor_y_Int);
  Punkt[8].x := {round(}P1.x - round(R_Vektor_y_Int);
  Punkt[8].y := {round(}P1.y + round(R_Vektor_x_Int);

  SetPolyFillMode(DC, Winding);
  Polygon(DC, Punkt, 9);

  SelectObject(DC, AlterPinsel);
  DeleteObject(Pinsel);
  SelectObject(DC, AlterStift);
  DeleteObject(Stift);
end;{Zeichne_vektor_doppelt}

{&TU34: Neue Funktion}
function GetVektorDoppeltRgn(P1, P2: TPoint): HRgn;
var
  R_Vektor_x,
  R_Vektor_y,
  R_Vektor_Laenge: Real48;
  R_Vektor_x_Int,
  R_Vektor_y_Int,
  R_Vektor_x_Mal_Fakt,
  R_Vektor_y_Mal_Fakt: Integer;
  Punkt: array[0..8] of TPoint;
begin{GetVektorDoppeltRgn}

  {Dieser Teil berechnet das Lot}

  {Fuﬂ und Spitze berechnen}
  if P1.x = P2.x then
  begin{ Fuﬂ waagrecht }
    R_Vektor_x_Int := 0;
    R_Vektor_y_Int := Vektor_Doppelt_Breite;
    if P2.y < P1.y then R_Vektor_y_Int := -Vektor_Doppelt_Breite;
  end 
  else if P1.y = P2.y then
  begin{ Fuﬂ senkreckt }
    R_Vektor_x_Int := Vektor_Doppelt_Breite;
    R_Vektor_y_Int := 0;
    if P2.x < P1.x then R_Vektor_x_Int := -Vektor_Doppelt_Breite;
  end 
  else
  begin{ Fuﬂ schief }
    R_Vektor_x := (P2.x - P1.x);{Richtungsvektor der Geraden }
    R_Vektor_y := (P2.y - P1.y);
    R_Vektor_Laenge := Sqrt(Sqr(R_Vektor_x) + Sqr(R_Vektor_y));
    R_Vektor_x_Int := Round(Vektor_Doppelt_Breite * R_Vektor_x / R_Vektor_Laenge);
    R_Vektor_y_Int := Round(Vektor_Doppelt_Breite * R_Vektor_y / R_Vektor_Laenge);
  end;

  R_Vektor_x_Mal_Fakt := R_Vektor_x_Int * Vektor_Doppelt_Fuss_Faktor;
  R_Vektor_y_Mal_Fakt := R_Vektor_y_Int * Vektor_Doppelt_Fuss_Faktor;

  {Definition des Pfeils mittels Polygonpunkten }

  Punkt[0].x := P1.x - R_Vektor_y_Mal_Fakt;
  Punkt[0].y := P1.y + R_Vektor_x_Mal_Fakt;
  Punkt[1].x := P1.x + R_Vektor_y_Mal_Fakt;
  Punkt[1].y := P1.y - R_Vektor_x_Mal_Fakt;
  Punkt[2].x := P1.x + R_Vektor_y_Int;
  Punkt[2].y := P1.y - R_Vektor_x_Int;
  Punkt[3].x := P2.x + R_Vektor_y_Int - R_Vektor_x_Int;
  Punkt[3].y := P2.y - R_Vektor_x_Int - R_Vektor_y_Int;
  Punkt[4].x := P2.x + R_Vektor_y_Mal_Fakt - R_Vektor_x_Mal_Fakt;
  Punkt[4].y := P2.y - R_Vektor_x_Mal_Fakt - R_Vektor_y_Mal_Fakt;
  Punkt[5].x := P2.x;
  Punkt[5].y := P2.y;
  Punkt[6].x := P2.x - R_Vektor_y_Mal_Fakt - R_Vektor_x_Mal_Fakt;
  Punkt[6].y := P2.y + R_Vektor_x_Mal_Fakt - R_Vektor_y_Mal_Fakt;
  Punkt[7].x := P2.x - R_Vektor_y_Int - R_Vektor_x_Int;
  Punkt[7].y := P2.y + R_Vektor_x_Int - R_Vektor_y_Int;
  Punkt[8].x := P1.x - R_Vektor_y_Int;
  Punkt[8].y := P1.y + R_Vektor_x_Int;

  GetVektorDoppeltRgn := CreatePolygonRgn(Punkt, 9,Winding);
end;{GetVektorDoppelRgn}

{&TU40:}
procedure Zeichne_PfeilM_HalbeSpitze(DC: HDC; P1, P2: TPoint; Laenge: Real48; L_Farbe, F_Farbe: TcoloR);
var
  Stift, AlterStift: HPen;
  Pinsel, AlterPinsel: HBrush;
  LogPinsel: TLogBrush;
  N_Vektor_x, N_Vektor_y, N_VektorLaenge: Real48;
  Punkt: array[0..3] of TPoint;
begin{Zeichne_PfeilM_HalbeSpitze}

  stift := createpen(temp_linienmuster, temp_liniendicke, l_farbe);{&SB102: ge‰ndert}
  if f_farbe = f_keine then logpinsel.lbstyle := bs_null 
  else logpinsel.lbstyle := bs_solid;

  AlterStift := SelectObject(DC, Stift);
  Pinsel := CreateBrushIndirect(LogPinsel);
  AlterPinsel := SelectObject(DC, Pinsel);

  if P1.x = P2.x then
  begin
    N_VektorLaenge := 1;
    N_Vektor_y := 0;
    if P1.y < P2.y then N_Vektor_x := -1 
    else N_Vektor_x := 1;
  end 
  else if P1.y = P2.y then
  begin
    N_VektorLaenge := 1;
    N_Vektor_x := 0;
    if P1.x > P2.x then N_Vektor_y := -1 
    else N_Vektor_y := 1;
  end 
  else
  begin
    N_Vektor_x := P1.y - P2.y;
    N_Vektor_y := P2.x - P1.x;
    N_VektorLaenge := Sqrt(Sqr(N_Vektor_x) + Sqr(N_Vektor_y));
  end;

  Punkt[0].x := P1.x;
  Punkt[0].y := P1.y;
  Punkt[1].x := P2.x;
  Punkt[1].y := P2.y;
  Punkt[2].x := P2.x + Round(N_Vektor_x * Laenge / N_VektorLaenge);
  Punkt[2].y := P2.y + Round(N_Vektor_y * Laenge / N_VektorLaenge);
  Punkt[3].x := P1.x + Round(N_Vektor_x * Laenge * (1 - Pfeil_SpitzenLaenge) / N_VektorLaenge);
  Punkt[3].y := P1.y + Round(N_Vektor_y * Laenge * (1 - Pfeil_SpitzenLaenge) / N_VektorLaenge);{&TU44:}

  SetPolyFillMode(DC, Winding);
  Polygon(DC, Punkt, 4);

  SelectObject(DC, AlterPinsel);
  SelectObject(DC, AlterStift);
  DeleteObject(Pinsel);
  DeleteObject(Stift);
end;{Zeichne_PfeilM_HalbeSpitze}

{&TU40:}
function GetPfeilMHalbeSpitzeRgn(P1, P2: TPoint; Laenge: Real48): HRgn;
var
  N_Vektor_x, N_Vektor_y, N_VektorLaenge: Real48;
  Punkt: array[0..3] of TPoint;
begin{GetPfeilMHalbeSpitzeRgn}
  if P1.x = P2.x then
  begin
    N_VektorLaenge := 1;
    N_Vektor_y := 0;
    if P1.y < P2.y then N_Vektor_x := -1 
    else N_Vektor_x := 1;
  end 
  else if P1.y = P2.y then
  begin
    N_VektorLaenge := 1;
    N_Vektor_x := 0;
    if P1.x > P2.x then N_Vektor_y := -1 
    else N_Vektor_y := 1;
  end 
  else
  begin
    N_Vektor_x := P1.y - P2.y;
    N_Vektor_y := P2.x - P1.x;
    N_VektorLaenge := Sqrt(Sqr(N_Vektor_x) + Sqr(N_Vektor_y));
  end;

  Punkt[0].x := P1.x;
  Punkt[0].y := P1.y;
  Punkt[1].x := P2.x;
  Punkt[1].y := P2.y;
  Punkt[2].x := P2.x + Round(N_Vektor_x * Laenge / N_VektorLaenge);
  Punkt[2].y := P2.y + Round(N_Vektor_y * Laenge / N_VektorLaenge);
  Punkt[3].x := P1.x + Round(N_Vektor_x * Laenge * (1 - Pfeil_SpitzenLaenge) / N_VektorLaenge);
  Punkt[3].y := P1.y + Round(N_Vektor_y * Laenge * (1 - Pfeil_SpitzenLaenge) / N_VektorLaenge);{&TU44:}

  GetPfeilMHalbeSpitzeRgn := CreatePolygonRgn(Punkt, 4,Winding);
end;{GetPfeilMHalbeSpitzeRgn}

{&TU40:}
procedure Zeichne_PfeilM_MitEcke(DC: HDC; P1, P2: TPoint; Laenge: Real48; L_Farbe, F_Farbe: TcoloR);
var
  Stift, AlterStift: HPen;
  Pinsel, AlterPinsel: HBrush;
  LogPinsel: TLogBrush;
  N_Vektor_x, N_Vektor_y, N_VektorLaenge: Real48;
  N_Vektor_x_mal_Laenge, N_Vektor_y_mal_Laenge,
  L_Vektor_x_mal_Breite, L_Vektor_y_mal_Breite: Integer;
  Punkt: array[0..6] of TPoint;
begin{Zeichne_PfeilM_MitEcke}
  if not ((P1.x = P2.x) and (P1.y = P2.y)) then
  begin
    stift := createpen(temp_linienmuster, temp_liniendicke, l_farbe);{&SB102: ge‰ndert}
    if f_farbe = f_keine then logpinsel.lbstyle := bs_null 
    else logpinsel.lbstyle := bs_solid;

    AlterStift := SelectObject(DC, Stift);
    LogPinsel.LBColor := F_Farbe;
    Pinsel := CreateBrushIndirect(LogPinsel);
    AlterPinsel := SelectObject(DC, Pinsel);

    if P1.x = P2.x then
    begin
      N_Vektor_y := 0;
      N_Vektor_x := P1.y - P2.y;
    end 
    else if P1.y = P2.y then
    begin
      N_Vektor_x := 0;
      N_Vektor_y := P2.x - P1.x;
    end 
    else
    begin
      N_Vektor_x := P1.y - P2.y;
      N_Vektor_y := P2.x - P1.x;
    end;

    N_VektorLaenge := Sqrt(Sqr(N_Vektor_x) + Sqr(N_Vektor_y));
    N_Vektor_x_mal_Laenge := Round(N_Vektor_x * Laenge * (1 - Pfeil_SpitzenLaenge) / N_VektorLaenge);
    N_Vektor_y_mal_Laenge := Round(N_Vektor_y * Laenge * (1 - Pfeil_SpitzenLaenge) / N_VektorLaenge);
    L_Vektor_x_mal_Breite := Round(-N_Vektor_y * Pfeil_SpitzenBreite / 2);
    L_Vektor_y_mal_Breite := Round(N_Vektor_x * Pfeil_Spitzenbreite / 2);{&TU44:}

    Punkt[0].x := P1.x;
    Punkt[0].y := P1.y;
    Punkt[1].x := P2.x;
    Punkt[1].y := P2.y;
    Punkt[2].x := P2.x + N_Vektor_x_mal_Laenge;
    Punkt[2].y := P2.y + N_Vektor_y_mal_Laenge;
    Punkt[3].x := P2.x - L_Vektor_x_mal_Breite + N_Vektor_x_mal_Laenge;
    Punkt[3].y := P2.y - L_Vektor_y_mal_Breite + N_Vektor_y_mal_Laenge;
    Punkt[4].x := (P2.x + P1.x) div 2 + Round(N_Vektor_x * Laenge / N_VektorLaenge);
    Punkt[4].y := (P2.y + P1.y) div 2 + Round(N_Vektor_y * Laenge / N_VektorLaenge);
    Punkt[5].x := P1.x + L_Vektor_x_mal_Breite + N_Vektor_x_mal_Laenge;
    Punkt[5].y := P1.y + L_Vektor_y_mal_Breite + N_Vektor_y_mal_Laenge;
    Punkt[6].x := P1.x + N_Vektor_x_mal_Laenge;
    Punkt[6].y := P1.y + N_Vektor_y_mal_Laenge;{&TU44:}

    SetPolyFillMode(DC, Winding);
    Polygon(DC, Punkt, 7);

    SelectObject(DC, AlterPinsel);
    SelectObject(DC, AlterStift);
    DeleteObject(Pinsel);
    DeleteObject(Stift);
  end;
end;{Zeichne_PfeilM_MitEcke}

{&TU40:}
function GetPfeilMMitEckeRgn(P1, P2: TPoint; Laenge: Real48): HRgn;
var
  N_Vektor_x, N_Vektor_y, N_VektorLaenge: Real48;
  N_Vektor_x_mal_Laenge, N_Vektor_y_mal_Laenge,
  L_Vektor_x_mal_Breite, L_Vektor_y_mal_Breite: Integer;
  Punkt: array[0..6] of TPoint;
begin{GetPfeilMMitEckeRgn}
  if not ((P1.x = P2.x) and (P1.y = P2.y)) then
  begin
    if P1.x = P2.x then
    begin
      N_Vektor_y := 0;
      N_Vektor_x := P1.y - P2.y;
    end 
    else if P1.y = P2.y then
    begin
      N_Vektor_x := 0;
      N_Vektor_y := P2.x - P1.x;
    end 
    else
    begin
      N_Vektor_x := P1.y - P2.y;
      N_Vektor_y := P2.x - P1.x;
    end;

    N_VektorLaenge := Sqrt(Sqr(N_Vektor_x) + Sqr(N_Vektor_y));
    N_Vektor_x_mal_Laenge := Round(N_Vektor_x * Laenge * (1 - Pfeil_SpitzenLaenge) / N_VektorLaenge);
    N_Vektor_y_mal_Laenge := Round(N_Vektor_y * Laenge * (1 - Pfeil_SpitzenLaenge) / N_VektorLaenge);
    L_Vektor_x_mal_Breite := Round(-N_Vektor_y * Pfeil_SpitzenBreite / 2);
    L_Vektor_y_mal_Breite := Round(N_Vektor_x * Pfeil_Spitzenbreite / 2);{&TU44:}

    Punkt[0].x := P1.x;
    Punkt[0].y := P1.y;
    Punkt[1].x := P2.x;
    Punkt[1].y := P2.y;
    Punkt[2].x := P2.x + N_Vektor_x_mal_Laenge;
    Punkt[2].y := P2.y + N_Vektor_y_mal_Laenge;
    Punkt[3].x := P2.x - L_Vektor_x_mal_Breite + N_Vektor_x_mal_Laenge;
    Punkt[3].y := P2.y - L_Vektor_y_mal_Breite + N_Vektor_y_mal_Laenge;
    Punkt[4].x := (P2.x + P1.x) div 2 + Round(N_Vektor_x * Laenge / N_VektorLaenge);
    Punkt[4].y := (P2.y + P1.y) div 2 + Round(N_Vektor_y * Laenge / N_VektorLaenge);
    Punkt[5].x := P1.x + L_Vektor_x_mal_Breite + N_Vektor_x_mal_Laenge;
    Punkt[5].y := P1.y + L_Vektor_y_mal_Breite + N_Vektor_y_mal_Laenge;
    Punkt[6].x := P1.x + N_Vektor_x_mal_Laenge;
    Punkt[6].y := P1.y + N_Vektor_y_mal_Laenge;{&TU44:}

    GetPfeilMMitEckeRgn := CreatePolygonRgn(Punkt, 7,Winding);
  end;
end;{GetPfeilMMitEckeRgn}

{&TU35:}
procedure Zeichne_Pfeil_Mehrfach(DC: HDC; P1, P2: TPoint; Laenge: Real48; L_Farbe, F_Farbe: TcoloR);
var
  Stift, AlterStift: HPen;
  Pinsel, AlterPinsel: HBrush;
  LogPinsel: TLogBrush;
  N_Vektor_x, N_Vektor_y, N_VektorLaenge: Real48;
  N_Vektor_x_mal_Laenge, N_Vektor_y_mal_Laenge: Integer;
  Punkt: array[0..4] of TPoint;
begin{Zeichne_Pfeil_Mehrfach}

  stift := createpen(temp_linienmuster, temp_liniendicke, l_farbe);{&SB102: ge‰ndert}
  if f_farbe = f_keine then logpinsel.lbstyle := bs_null 
  else logpinsel.lbstyle := bs_solid;

  AlterStift := SelectObject(DC, Stift);
  LogPinsel.LBColor := F_Farbe;
  Pinsel := CreateBrushIndirect(LogPinsel);
  AlterPinsel := SelectObject(DC, Pinsel);

  if P1.x = P2.x then
  begin
    N_VektorLaenge := 1;
    N_Vektor_y := 0;
    if P1.y < P2.y then N_Vektor_x := -1 
    else N_Vektor_x := 1;
  end 
  else if P1.y = P2.y then
  begin
    N_VektorLaenge := 1;
    N_Vektor_x := 0;
    if P1.x > P2.x then N_Vektor_y := -1 
    else N_Vektor_y := 1;
  end 
  else
  begin
    N_Vektor_x := P1.y - P2.y;
    N_Vektor_y := P2.x - P1.x;
    N_VektorLaenge := Sqrt(Sqr(N_Vektor_x) + Sqr(N_Vektor_y));
  end;

  N_Vektor_x_mal_Laenge := Round(N_Vektor_x * Laenge * (1 - Pfeil_SpitzenLaenge) / N_VektorLaenge);
  N_Vektor_y_mal_Laenge := Round(N_Vektor_y * Laenge * (1 - Pfeil_SpitzenLaenge) / N_VektorLaenge);

  Punkt[0].x := P1.x;
  Punkt[0].y := P1.y;
  Punkt[1].x := P2.x;
  Punkt[1].y := P2.y;
  Punkt[2].x := P2.x + N_Vektor_x_mal_Laenge;
  Punkt[2].y := P2.y + N_Vektor_y_mal_Laenge;
  Punkt[3].x := (P2.x + P1.x) div 2 + Round(N_Vektor_x * Laenge / N_VektorLaenge);;
  Punkt[3].y := (P2.y + P1.y) div 2 + Round(N_Vektor_y * Laenge / N_VektorLaenge);
  Punkt[4].x := P1.x + N_Vektor_x_mal_Laenge;
  Punkt[4].y := P1.y + N_Vektor_y_mal_Laenge;

  SetPolyFillMode(DC, Winding);
  Polygon(DC, Punkt, 5);

  SelectObject(DC, AlterPinsel);
  SelectObject(DC, AlterStift);
  DeleteObject(Pinsel);
  DeleteObject(Stift);
end;{Zeichne_Pfeil_Mehrfach}

{&TU35:}
function GetPfeilMehrfachRgn(P1, P2: TPoint; Laenge: Real48): HRgn;
var
  N_Vektor_x, N_Vektor_y, N_VektorLaenge: Real48;
  N_Vektor_x_mal_Laenge, N_Vektor_y_mal_Laenge: Integer;
  Punkt: array[0..4] of TPoint;
begin{GetPfeilMehrfachRgn}

  if P1.x = P2.x then
  begin
    N_VektorLaenge := 1;
    N_Vektor_y := 0;
    if P1.y < P2.y then N_Vektor_x := -1 
    else N_Vektor_x := 1;
  end 
  else if P1.y = P2.y then
  begin
    N_VektorLaenge := 1;
    N_Vektor_x := 0;
    if P1.x > P2.x then N_Vektor_y := -1 
    else N_Vektor_y := 1;
  end 
  else
  begin
    N_Vektor_x := P1.y - P2.y;
    N_Vektor_y := P2.x - P1.x;
    N_VektorLaenge := Sqrt(Sqr(N_Vektor_x) + Sqr(N_Vektor_y));
  end;

  N_Vektor_x_mal_Laenge := Round(N_Vektor_x * Laenge * (1 - Pfeil_SpitzenLaenge) / N_VektorLaenge);
  N_Vektor_y_mal_Laenge := Round(N_Vektor_y * Laenge * (1 - Pfeil_SpitzenLaenge) / N_VektorLaenge);

  Punkt[0].x := P1.x;
  Punkt[0].y := P1.y;
  Punkt[1].x := P2.x;
  Punkt[1].y := P2.y;
  Punkt[2].x := P2.x + N_Vektor_x_mal_Laenge;
  Punkt[2].y := P2.y + N_Vektor_y_mal_Laenge;
  Punkt[3].x := (P2.x + P1.x) div 2 + Round(N_Vektor_x * Laenge / N_VektorLaenge);;
  Punkt[3].y := (P2.y + P1.y) div 2 + Round(N_Vektor_y * Laenge / N_VektorLaenge);
  Punkt[4].x := P1.x + N_Vektor_x_mal_Laenge;
  Punkt[4].y := P1.y + N_Vektor_y_mal_Laenge;

  GetPfeilMehrfachRgn := CreatePolygonRgn(Punkt, 5,Winding);
end;{GetPfeilMehrfachRgn}

{&TU15: ƒnderungen in zeichne_feder analog zu denen an zeichne_vektor vorgenommen}
procedure zeichne_feder(DC: HDC; p1, p2: Tpoint; federbreite: Integer; anzahl_f: Integer; farbe: TcoloR);
var 
  stift, alterstift: hpen;
  n_x,
  n_y,
  l_x,
  l_y,
  d_x, {TU15: Aus Tempogr¸nden zwei neue Variable}
  d_y,
  {lot_laenge,} {&TU15: Variable ¸berfl¸ssig}
  federschritt,
  x, y, {ri,} {&TU15: dito}
  hypo: Real48;
  i: Integer;
begin{Zeichne_feder}

  {&TU15: Diese Sicherheitsabfrage soll sp‰ter in die Dialogbox ...}
{If anzahl_f < 1 then
   anzahl_f := 1;
  If FederBreite < 2 then
   FederBreite := 2;}
  {&TU15: Ende Fehlerabfrage}
  {&TU33: Fehlerabfrage nun in TFeder_Diag in ELEMENTE}

  stift := createpen(temp_linienmuster, temp_liniendicke, farbe);{&SB102: ge‰ndert}

  alterstift := selectobject(DC, stift);
  {Dieser Teil berechnet das Lot}
  {&TU15: Sicherheitsabfrage ¸berfl¸ssig, bei Gleichheit wird Feder waagrecht}
{  if not((p1.x = p2.x) and (p1.y = p2.y) ) then  
  begin Kommentar: Fuﬂ und Spitze zeichnen}
  if p1.x = p2.x then
  {&TU15: ‹berfl¸ssige Klammern entfernt}
  begin{ Feder senkrecht }
    l_y := 0;
    n_x := 0;
    if P2.y > P1.y then
    {&TU15: Die Richtungen korigieren}
    begin
      l_x := -federbreite;
      n_y := 1;
      hypo := p2.y - p1.y;
    end 
    else
    begin
      l_x := federbreite;
      n_y := -1;
      hypo := p1.y - p2.y;
    end;
  end
  { Feder senkrecht }
  else if p1.y = p2.y then
  {&TU15: Klammern entfernt}
  begin{ Feder waagrecht }
    l_x := 0;
    n_y := 0;
    if P1.x > P2.x then
    {&TU15: Richtungen korrigiert, spart sp‰ter umst‰ndliche Korrekturen}
    begin
      l_y := -federbreite;
      n_x := -1;
      hypo := p1.x - p2.x;
    end 
    else
    begin
      l_y := federbreite;
      n_x := 1;
      hypo := p2.x - p1.x;
    end;
  end
  { Feder waagrecht }
  else
  begin{ Feder schief }
    n_x := p2.x - p1.x;{Richtungsvektor der Gerade }
    n_y := p2.y - p1.y;
    hypo := sqrt(sqr(n_x) + sqr(n_y));
    n_x := n_x / hypo;
    n_y := n_y / hypo;
    l_x := -n_y * federbreite;{Richtungsvektor der Lotgerade,¸ber SKP}
    l_y := n_x * federbreite;
{   lot_laenge := sqrt(sqr(l_x)+sqr(l_y));
   l_x := (l_x / lot_laenge);
   l_y := (l_y / lot_laenge);} {&TU15: Nach meiner Methode ist das alles schon korrekt normiert}
  end;{ Feder schief }
{  l_x := l_x * federbreite;
  l_y := l_y * federbreite;} {&TU15: Schon erledigt}
  federschritt := (hypo - Feder_Stiel shl 1) / anzahl_f;{&TU15: F¸r die Schˆnheit ein Stielchen}
  moveto(DC, p1.x, p1.y);
  d_x := n_x * Feder_Stiel;
  d_y := n_y * Feder_Stiel;
  x := p1.x + d_x;
  y := p1.y + d_y;
  lineto(DC, Round(x), Round(y));{&TU15: Das Stielchen ...}
{  ri := 1;
	moveto(DC,round(x),round(y));} {&TU15: Das ri ist auch nicht schneller als die direkte Invertierung
                                         von l_x und l_y, da damit (real48-)multipliziert werden muﬂ}
  n_x := n_x * federschritt;
  n_y := n_y * federschritt;
  x := x + 0.5 * n_x;
  y := y + 0.5 * n_y;
  if (x + l_x > -1000) and (x + l_x < 3000) and (y + l_y > -1000) and (y + l_y < 3000) then {&CK-}
    lineto(DC, Round(x + l_x), Round(y + l_y));
  for i := 1 to anzahl_f - 1 do
  begin
    {   ri := -ri;} {&TU15: ri gelˆscht}
    l_x := -l_x;
    l_y := -l_y;
    x := x + n_x;
    y := y + n_y;
    lineto(DC, round(x + l_x), round(y + l_y));{&TU15: Hier wurde mit ri multipliziert}
  end;
  lineto(DC, Round(p2.x - d_x), Round(p2.y - d_y));{&TU15: Wieder das Stielchen ...}
  lineto(DC, p2.x, p2.y);
  {end;} {Fuﬂ und Spitze zeichnen}
  selectobject(DC, alterstift);
  deleteobject(Stift);
end;{Zeichne_feder}

{%PK7}
procedure zeichne_Widerstandkette(DC: HDC; p1, p2: Tpoint; l_breite, W_breite, W_laenge,
  W_anzahl: Integer; W_posx, W_posy: Real48; l_farbe, f_farbe: TcoloR);
var 
  stift, alterstift: hpen;
  LogBrush: TLogBrush;
  Brush, altBrush: HBrush;
  {    Rgn :HRgn;}
  NewRop,
  saverop: Integer;
  alter_polyfillmode,
  i: Integer;
  x, y, fx, fy,
  xu, xo, yu, yo,
  W_platzx,
  W_platzy,
  W_platzr,
  W_lx,
  W_ly,
  W_lr,
  w_hlaengex,
  w_hlaengey,
  W_hbreitex,
  W_hbreitey: Real48;
  w: array[0..4] of TPoint;
begin{Zeichne_Widerstandkette}
  if not ((p1.x = p2.x) and (p1.y = p2.y)) then
  begin
    {Zeichne Linie Anfang}

    stift := createpen(temp_linienmuster, temp_liniendicke, l_farbe);{&SB102: ge‰ndert}

    alterstift := selectobject(DC, stift);
    {  NewRop := r2_notxorpen;} {Die auskommentierten Zeilen ermˆglichen Zeichnenn im XOR-Stil}
    {  Saverop := setrop2(DC,NewROP);}
    moveto(DC, p1.x, p1.y);
    lineto(DC, p2.x, p2.y);
    lineto(DC, p2.x, p2.y);
    {  SetRop2(DC,SaveRop);}
    selectobject(DC, alterstift);
    deleteobject(Stift);
    {Zeichne Linie Ende}

{writeln('P1.x',P1.x,'     P1.y',P1.y);
writeln('P2.x',P2.x,'     P2.y',P2.y);}
    if (W_anzahl > 0) and ((p1.x <> p2.x) or (p1.y <> p2.y)) then
    begin{Anfang Zeichne die Widerst‰nde}
      W_lx := p2.x - p1.x;
      W_ly := p2.y - p1.y;
      W_lr := sqrt(sqr(W_lx) + sqr(W_ly));
      W_platzx := W_lx / W_anzahl;
      W_platzy := W_ly / W_anzahl;
      if W_lr = 0 then W_lr := 1;
      fx := W_lx / W_lr;
      fy := W_ly / W_lr;
      w_hlaengex := 0.5 * fx * W_laenge;
      w_hlaengey := 0.5 * fy * W_laenge;
      W_hbreitex := 0.5 * fy * W_breite;
      W_hbreitey := 0.5 * fx * W_breite;

      stift := createpen(temp_linienmuster, temp_liniendicke, l_farbe);{&SB102: ge‰ndert}
      if f_farbe = f_keine then logbrush.lbstyle := bs_null 
      else logbrush.lbstyle := bs_solid;
      with Logbrush do
      begin
        lbColor := f_farbe;
        lbHatch := HS_DiagCross;
      end;
      Brush := CreateBrushIndirect(LogBrush);

      altBrush := selectObject(DC, brush);
      alterstift := selectobject(DC, stift);
      x := p1.x + W_Posx;
      y := p1.y + W_Posy;
      for i := 1 to W_anzahl do
      begin
        xu := x - W_hlaengex;
        xo := x + W_hlaengex;
        yu := y - W_hlaengey;
        yo := y + W_hlaengey;
        w[0].x := round(xu + w_hbreitex);
        w[0].y := round(yu - w_hbreitey);
        w[1].x := round(xu - w_hbreitex);
        w[1].y := round(yu + w_hbreitey);
        w[3].x := round(xo + w_hbreitex);
        w[3].y := round(yo - w_hbreitey);
        w[2].x := w[3].x + w[1].x - w[0].x;
        w[2].y := w[3].y + w[1].y - w[0].y;
        w[4] := w[0];

{  Rgn:=CreatePolygonRgn(w,4,Winding);
  FillRgn(DC,Rgn,Brush);
	DeleteObject(Rgn);}

        Polygon(DC, w, 5);

(*  moveto(DC,w[0].x,w[0].y);
  lineto(DC,w[1].x,w[1].y);
{  moveto(DC,w[1].x,w[1].y);}
  lineto(DC,w[2].x,w[2].y);
  lineto(DC,w[3].x,w[3].y);
{  moveto(DC,w[3].x,w[3].y);}
  lineto(DC,w[0].x,w[0].y);*)

        x := x + W_platzx;
        y := y + W_platzy;
      end;

      selectobject(DC, altBrush);
      deleteobject(Brush);
      selectobject(DC, alterstift);
      deleteobject(Stift);
		end;
  end;
end;{Zeichne_Widerstandkette}


procedure zeichne_bitmap(DC: HDC; position1: TPoint; Nummer: Integer; modus: Boolean; bitmapptr: pointer);{&SB11: ge‰ndert}
var 
  breite,
  hoehe: Word;
  px, py: Word;
  pcolor: TcoloR;
  bitmap: pbitmapx;
  zwischenbild: tbitmap;
  tempcanvas: tcanvas;
begin{zeichne_bitmap}

  {bildhandle := loadbitmap(hinstance, PBitmaps[Nummer] );} {&SB11: ausgeklammert, da bei Eigenschaften geladen}

  bitmap := bitmapptr;{&SB11: neu}

  breite := bitmapbreite[nummer];
  hoehe := bitmaphoehe[nummer];
	{zeichenbrett := createcompatibledc(DC);} { Kompatiblen DC erstellen }
  {&SB11: ausgeklammert, da bei Eigenschaften erstellt}

  {alterstift := SelectObject(zeichenbrett,bildhandle);} {Hier wird die Bitmap in den komp.DC geschrieben }
  {&SB11: ausgeklammert, da bei Eigenschaften erstellt}

	if modus then
	begin
		TransparentBitBltEx(bitmap^.bild.Canvas.Handle, dc, Rect(0, 0, Breite, Hoehe), Rect(position1.x, position1.y, position1.x + Breite, position1.y + Hoehe), clWhite);
(*		if pakmaform.global_zwischenspeichern then
		{&SB11: neu}
		begin
			if dc = tgedit(bitmap^.fparent).hintergrund_canvas.handle then tempcanvas := tgedit(bitmap^.fparent).hintergrund_canvas
			else tempcanvas := tgedit(bitmap^.fparent).animations_canvas;
			tempcanvas.copymode := srcand;
			tempcanvas.draw(position1.x, position1.y, bitmap^.maske);
			tempcanvas.copymode := srcinvert;
			tempcanvas.copyrect(rect(position1.x, position1.y, position1.x + breite, position1.y + hoehe), bitmap^.bild.canvas, rect(0,0,breite, hoehe));
			tempcanvas.copymode := srccopy;
		end
		else
		begin
			tempcanvas := bitmap^.fparent.canvas;
			zwischenbild := tbitmap.Create;
			zwischenbild.Width := breite;
			zwischenbild.Height := hoehe;
			zwischenbild.canvas.copyrect(rect(0,0,breite, hoehe), tempcanvas, rect(position1.x, position1.y, position1.x + breite, position1.y + hoehe));
			zwischenbild.canvas.copymode := srcand;
			zwischenbild.canvas.draw(0,0,bitmap^.maske);
			zwischenbild.canvas.copymode := srcinvert;
			zwischenbild.canvas.draw(0,0,bitmap^.bild);
			zwischenbild.canvas.copymode := srccopy;
			tempcanvas.draw(position1.x, position1.y, zwischenbild);
			zwischenbild.Free;
		end;*)
	end
	else if not pakmaform.global_zwischenspeichern then
	begin
		tempcanvas := bitmap^.fparent.canvas;
		tempcanvas.copymode := whiteness;
		tempcanvas.CopyRect(Rect(position1.x, position1.y, position1.x + Breite, position1.y + Hoehe), tempCanvas, Rect(position1.x, position1.y, position1.x + Breite, position1.y + Hoehe));
		tempcanvas.copymode := srccopy;
	end;
	{	SelectObject(Zeichenbrett,alterstift);} { Alten Zustand herstellen (unbeding nˆtig) }
	{&SB11: ausgeklammert, da bei Eigenschaften erstellt}

	{DeleteDC(Zeichenbrett);} { Den kompatiblen DC verwerfen  }
  {deleteobject(bildhandle);}
  {&SB11: ausgeklammert, da bei Eigenschaften erstellt}
end;{zeichne_bitmap}

procedure zeichne_kreis(DC: HDC; position1, position2: Tpoint; l_farbe, f_farbe: TcoloR);
var 
  stift, alterstift: hpen;
  pinsel, alterpinsel: hbrush;
  lopin: TLogbrush;
  recht: Trect;
  r: Integer;
begin{zeichne_kreis}

  stift := createpen(temp_linienmuster, temp_liniendicke, l_farbe);{&SB102: ge‰ndert}
  if f_farbe = f_keine then lopin.lbstyle := bs_null 
  else lopin.lbstyle := bs_solid;

  lopin.lbcolor := f_farbe;
  pinsel := createbrushindirect(lopin);
  alterstift := selectobject(DC, stift);
  alterpinsel := selectobject(DC, Pinsel);
	r := round(abstand_p_p(position1, position2));
  {  rechteck(position1.x-r,position1.y-r,position1.x+r,position1.y+r,recht);}

  ellipse(DC, position1.x - r, position1.y - r, position1.x + r, position1.y + r);
  {&TU16: Direkter Einsatz der Argumente: eine Prozedur und eine Variable erspart}

  selectobject(DC, alterpinsel);
  selectobject(DC, alterstift);
  deleteobject(Stift);
  deleteobject(pinsel);
end;{zeichne_kreis}

procedure zeichne_pfeilNeu(DC: HDC; p1, p2: TPoint; Width, length: Real48; FesteLaenge: Boolean;
	drehpunkt: Boolean; l_farbe, f_farbe: TcoloR);
begin
	if Width = 0 then Exit;
	if not FesteLaenge then length := sqrt(sqr(p1.x - p2.x) + sqr(p1.y - p2.y));
  zeichne_pfeil(dc, p1, p2, width, length, drehpunkt, l_farbe, f_farbe);
end;

{&TU18: ƒnderungen analog zu denen in zeichne_vektor vorgenommen, Temposteigerung}
procedure zeichne_pfeil(DC: HDC; p1, p2: TPoint; Width, length: Real48;
	drehpunkt: Boolean; l_farbe, f_farbe: TcoloR);
var
	stift, alterstift: hpen;
	pinsel, alterpinsel: hbrush;
	punkt: array[0..6] of TPoint;{&TU18: einen TPoint gespart, Polygon verbindet automatisch}
  lopin: TLogbrush;
  n_x, n_y, {l_x,l_y,}hypo{,lot_laenge}: Real48;
  i, {&TU18: Nun ¸berfl¸ssig, revidiert ...}
  n_x_int, n_y_int, l_x_int, l_y_int,
  n_x_mal_laenge, n_y_mal_laenge, l_x_mal_breite, l_y_mal_breite: Integer;{TU18: Neue Variable ...}
begin{zeichne_pfeil}
{&TU17: Die Variablen Spitzenlaenge und Spitzenbreite umbenannt in Pfeil_SpitzenLaenge und
         Pfeil_SpitzenBreite und in den Konstantenteil der MSUTILS verschoben}

  stift := createpen(temp_linienmuster, temp_liniendicke, l_farbe);{&SB102: ge‰ndert}
  if f_farbe = f_keine then lopin.lbstyle := bs_null 
  else lopin.lbstyle := bs_solid;

  lopin.lbcolor := f_farbe;
  pinsel := createbrushindirect(lopin);
  alterstift := selectobject(DC, stift);
  alterpinsel := selectobject(DC, Pinsel);
  {*********}
  {Dieser Teil berechnet das Lot}
{ if not((p1.x = p2.x) and (p1.y = p2.y) ) then
  begin }{Fuﬂ und Spitze zeichnen} {&TU18: Sicherheitsabfrage ¸berfl¸ssig}
  if p1.x = p2.x then
  {&TU18: Klammern gelˆscht}
  begin{ Fuﬂ waagrecht }
{l_y := 0;
    l_x := 1;} {&TU18:}
    n_x := 0;
    if p2.y < p1.y then {&TU18: Sichere Zuweisung in If-Statement}
      n_y := -1 
    else n_y := 1;
  end
	{ Fuﬂ waagrecht }
  else if p1.y = p2.y then
  {&TU18: Klammern gelˆscht}
  begin{ Fuﬂ senkreckt }
{l_x := 0;
    l_y := 1;} {&TU18:}
    n_y := 0;
    if p2.x < p1.x then {&TU18:}
      n_x := -1 
    else n_x := 1;
  end
  { Fuﬂ senkrecht }
  else
  begin{ Fuﬂ schief }
    n_x := p2.x - p1.x;{(Normalen) Nein, Richtungsvektor der Geraden }
    n_y := p2.y - p1.y;{&TU18: ‹berfl¸ssige Klammern gelˆscht}
    hypo := sqrt(sqr(n_x) + sqr(n_y));
    n_x := n_x / hypo;
    n_y := n_y / hypo;
{   l_x := 1;                     Kommentar: Richtungsvektor der Lotgerade,¸ber SKP
   l_y := -(n_x / n_y);
   lot_laenge := sqrt(sqr(l_x)+sqr(l_y));
   l_x := l_x / lot_laenge;
	 l_y := l_y / lot_laenge;} {&TU18: ‹berfl¸ssiges gelˆscht}
  end;{ Fuﬂ schief }

  {&TU18: Berechnungen zur Punktdefinition}

  n_x_int := Round(n_x * length);
  n_y_int := Round(n_y * length);
  l_x_int := Round(-n_y * Width);
  l_y_int := Round(n_x * Width);
  n_x_mal_laenge := Round(n_x * length * (1 - Pfeil_SpitzenLaenge));
  n_y_mal_laenge := Round(n_y * length * (1 - Pfeil_SpitzenLaenge));
  l_x_mal_breite := Round(-n_y * Width * (1 + Pfeil_SpitzenBreite));
  l_y_mal_breite := Round(n_x * Width * (1 + Pfeil_SpitzenBreite));

  {&TU18: Diese Berechnungen in die Punktdefinition}

  if drehpunkt then
  {&TU18: Dieser Fall ist hier leichter zu behandeln}
  begin
    p1.x := p1.x - n_x_int div 2;
		p1.y := p1.y - n_y_int div 2;
  end;

  punkt[0].x := p1.x - l_x_int;
  punkt[0].y := p1.y - l_y_int;
  punkt[1].x := p1.x + l_x_int;
  punkt[1].y := p1.y + l_y_int;
  punkt[2].x := p1.x + l_x_int + n_x_mal_laenge;
  punkt[2].y := p1.y + l_y_int + n_y_mal_laenge;
  punkt[3].x := p1.x + l_x_mal_breite + n_x_mal_laenge;
  punkt[3].y := p1.y + l_y_mal_breite + n_y_mal_laenge;
  punkt[4].x := p1.x + n_x_int;
  punkt[4].y := p1.y + n_y_int;
  punkt[5].x := p1.x - l_x_mal_breite + n_x_mal_laenge;
  punkt[5].y := p1.y - l_y_mal_breite + n_y_mal_laenge;
  punkt[6].x := p1.x - l_x_int + n_x_mal_laenge;
  punkt[6].y := p1.y - l_y_int + n_y_mal_laenge;

  if Width < 0 then {Kommentar: Pfeil spiegeln}
    for i := 0 to 6 do
    begin
      punkt[i].x := 2 * p1.x + n_x_int - punkt[i].x;
      punkt[i].y := 2 * p1.y + n_y_int - punkt[i].y;
    end;{&TU18: Dieser Teil scheint nun ¸berfl¸ssig, TU47: Revidiert}

{  if drehpunkt then     Kommentar: Drehpunkt liegt in der Mitte !
  for i := 0 to 7 do
  begin
   punkt[i].x := round(punkt[i].x-n_x*length/2);
   punkt[i].y := round(punkt[i].y-n_y*length/2);
  end;} {&TU18: In eine Ver‰nderung von p1 vor der Berechnung verlegt}

  setpolyfillmode(DC, winding);
  polygon(DC, punkt, 7);{&TU18: Ein Punkt weniger}

  {end;} {Fuﬂ und Spitze zeichnen}
  {*********}
  selectobject(DC, alterpinsel);
  selectobject(DC, alterstift);
  deleteobject(Stift);
  deleteobject(pinsel);
end;{zeichne_pfeil}

function GetPfeilNeuRegion(p1, p2: TPoint; drehpunkt: Boolean; Width, length: Real48; FesteLaenge: Boolean): HRgn;
begin
	if not FesteLaenge then length := sqrt(sqr(p1.x - p2.x) + sqr(p1.y - p2.y));
	GetPfeilNeuRegion := GetPfeilRegion(p1, p2, drehpunkt, Width, length);
end;


{&TU20: ƒnderung: an &TU18 in Zeichne_Pfeil angepaﬂt}
function GetPfeilRegion(p1, p2: TPoint; drehpunkt: Boolean; Width, length: Real48): HRgn;
var 
  punkt: array[0..6] of TPoint;{&TU20: Ein Punkt weniger ...}
  n_x, n_y, {l_x,l_y,}hypo{,lot_laenge}: Real48;{&TU20: unnˆtige Variablen}
  n_x_int, n_y_int, l_x_int, l_y_int,
  n_x_mal_laenge, n_y_mal_laenge, l_x_mal_breite, l_y_mal_breite, i: Integer;
begin{zeichne_pfeil}
{  spitzenlaenge := 0.2;
  spitzenbreite := 0.3;} {&TU20 Sind nun leicht umbenannt Konstanten in der Const-Deklaration}
  {Dieser Teil berechnet das Lot}
{if not((p1.x = p2.x) and (p1.y = p2.y) ) then
  begin} {Fuﬂ und Spitze zeichnen} {&TU20: Auch hier Fehlerpr¸fung streichen}
  if p1.x = p2.x then
  {&TU20: Klammern gelˆscht ...}
  begin{ Fuﬂ waagrecht }
{ l_y := 0;
    l_x := 1;
    n_x := 0;
    n_y := 1;
    if p2.y < p1.y then n_y := -1;}
    n_x := 0;
    if p2.y < p1.y then n_y := -1 
    else n_y := 1;{&TU20: Aus zeichne_pfeil kopiert ...}
  end
  { Fuﬂ waagrecht }
  else if p1.y = p2.y then
  {&TU20: Klammern gelˆscht ...}
  begin{ Fuﬂ senkreckt }
{ l_x := 0;
    l_y := 1;
    n_x := 1;
    n_y := 0;
		if p2.x < p1.x then n_x := -1;}
    n_y := 0;
    if p2.x < p1.x then n_x := -1 
    else n_x := 1;{&TU20: Aus zeichne_pfeil ...}
  end
  { Fuﬂ senkrecht }
  else
  begin{ Fuﬂ schief }
{   n_x := (p2.x - p1.x);    Kommentar: Normalenvektor der Gerade
   n_y := (p2.y - p1.y);
   hypo := sqrt(sqr(n_x)+sqr(n_y));
   n_x := n_x/hypo;
   n_y := n_y/hypo;
   l_x := 1;                     Kommentar: Richtungsvektor der Lotgerade,¸ber SKP
   l_y := -(n_x / n_y);
   lot_laenge := sqrt(sqr(l_x)+sqr(l_y));
   l_x := l_x / lot_laenge;
   l_y := l_y / lot_laenge;}
    n_x := p2.x - p1.x;{ Richtungsvektor der Geraden }
    n_y := p2.y - p1.y;
    hypo := sqrt(sqr(n_x) + sqr(n_y));
    n_x := n_x / hypo;
    n_y := n_y / hypo;{&TU20: Aus zeichne_pfeil ...}
  end;{ Fuﬂ schief }

  {&TU20: Berechnungen zur Punktdefinition}

  n_x_int := Round(n_x * length);
  n_y_int := Round(n_y * length);
  l_x_int := Round(-n_y * Width);
  l_y_int := Round(n_x * Width);
  n_x_mal_laenge := Round(n_x * length * (1 - Pfeil_SpitzenLaenge));
  n_y_mal_laenge := Round(n_y * length * (1 - Pfeil_SpitzenLaenge));
  l_x_mal_breite := Round(-n_y * Width * (1 + Pfeil_SpitzenBreite));
  l_y_mal_breite := Round(n_x * Width * (1 + Pfeil_SpitzenBreite));

  {&TU20: Diese Berechnungen in die Punktdefinition}

  if drehpunkt then
  begin
    p1.x := p1.x - n_x_int div 2;
    p1.y := p1.y - n_y_int div 2;
  end;

  punkt[0].x := p1.x - l_x_int;
  punkt[0].y := p1.y - l_y_int;
  punkt[1].x := p1.x + l_x_int;
  punkt[1].y := p1.y + l_y_int;
  punkt[2].x := p1.x + l_x_int + n_x_mal_laenge;
  punkt[2].y := p1.y + l_y_int + n_y_mal_laenge;
  punkt[3].x := p1.x + l_x_mal_breite + n_x_mal_laenge;
  punkt[3].y := p1.y + l_y_mal_breite + n_y_mal_laenge;
  punkt[4].x := p1.x + n_x_int;
  punkt[4].y := p1.y + n_y_int;
  punkt[5].x := p1.x - l_x_mal_breite + n_x_mal_laenge;
  punkt[5].y := p1.y - l_y_mal_breite + n_y_mal_laenge;
  punkt[6].x := p1.x - l_x_int + n_x_mal_laenge;
  punkt[6].y := p1.y - l_y_int + n_y_mal_laenge;

  if Width < 0 then {Kommentar: Pfeil spiegeln}
    for i := 0 to 6 do
    begin
      punkt[i].x := 2 * p1.x + n_x_int - punkt[i].x;
      punkt[i].y := 2 * p1.y + n_y_int - punkt[i].y;
    end;{&TU47:}

{  Kommentar: punkt[0]
  punkt[0].x := round(p1.x-l_x*width);
  punkt[0].y := round(p1.y-l_y*width);
  Kommentar: punkt[1]
  punkt[1].x := round(p1.x+l_x*width);
  punkt[1].y := round(p1.y+l_y*width);
  Kommentar: punkt[2]
  punkt[2].x := round(p1.x+l_x*width+n_x*(1-spitzenlaenge)* length);
	punkt[2].y := round(p1.y+l_y*width+n_y*(1-spitzenlaenge)*length);
  Kommentar: punkt[3]
  punkt[3].x := round(p1.x+l_x*(1+spitzenbreite)*width+n_x*(1-spitzenlaenge)* length);
  punkt[3].y := round(p1.y+l_y*(1+spitzenbreite)*width+n_y*(1-spitzenlaenge)*length);
  Kommentar: punkt[4]
  punkt[4].x := round(p1.x+n_x*length);
  punkt[4].y := round(p1.y+n_y*length);
  Kommentar: punkt[5]
  punkt[5].x := round(p1.x-l_x*(1+spitzenbreite)*width+n_x*(1-spitzenlaenge)* length);
  punkt[5].y := round(p1.y-l_y*(1+spitzenbreite)*width+n_y*(1-spitzenlaenge)*length);
  Kommentar: punkt[6]
  punkt[6].x := round(p1.x-l_x*width+n_x*(1-spitzenlaenge)* length);
  punkt[6].y := round(p1.y-l_y*width+n_y*(1-spitzenlaenge)*length);
  Kommentar: punkt[7]
  punkt[7].x := round(p1.x-l_x*width);
  punkt[7].y := round(p1.y-l_y*width);

  if drehpunkt then Kommentar: Drehpunkt liegt in der Mitte !
  for i := 0 to 7 do
  begin
   punkt[i].x := round(punkt[i].x-n_x*length/2);
   punkt[i].y := round(punkt[i].y-n_y*length/2);
  end;}

  GetPfeilRegion := createpolygonrgn(punkt, 7,winding);{&TU20: Nur 7 Punkte}

  {*********}
  {end;}
end;

{&TU19: Zeichenroutine f¸r den neuen Typ Pfeil_OhneEcke}
procedure Zeichne_Pfeil_OhneEcke(DC: HDC; P1, P2: TPoint; Breite, Laenge: Real48;
  Drehpunkt: Boolean; L_Farbe, F_Farbe: TcoloR);
var
  Stift, AlterStift: HPen;
  Pinsel, AlterPinsel: HBrush;
  Punkt: array[0..4] of TPoint;
  LogPinsel: TLogbrush;
  R_Vektor_x, R_Vektor_y, R_Vektor_Laenge: Real48;
  R_Vektor_x_Int, R_Vektor_y_Int, L_Vektor_x_Int, L_Vektor_y_Int,
  R_Vektor_x_mal_Laenge, R_Vektor_y_mal_Laenge, i: Integer;
begin{Zeichne_Pfeil_OhneEcke}

  stift := createpen(temp_linienmuster, temp_liniendicke, l_farbe);{&SB102: ge‰ndert}
  if f_farbe = f_keine then logpinsel.lbstyle := bs_null 
  else logpinsel.lbstyle := bs_solid;

  LogPinsel.LBColor := F_Farbe;
  Pinsel := CreateBrushIndirect(LogPinsel);
  AlterStift := SelectObject(DC, Stift);
  AlterPinsel := SelectObject(DC, Pinsel);

  {Dieser Teil berechnet das Lot}

  if P1.x = P2.x then
  begin{ Fuﬂ waagrecht }
    R_Vektor_x := 0;
    if P2.y < P1.y then R_Vektor_y := -1 
    else R_Vektor_y := 1;
  end 
  else if P1.y = P2.y then
  begin{ Fuﬂ senkreckt }
    R_Vektor_y := 0;
    if P2.x < P1.x then R_Vektor_x := -1 
    else R_Vektor_x := 1;
  end 
  else
  begin{ Fuﬂ schief }
    R_Vektor_x := P2.x - P1.x;{ Richtungsvektor der Geraden }
    R_Vektor_y := P2.y - P1.y;
    R_Vektor_Laenge := Sqrt(Sqr(R_Vektor_x) + Sqr(R_Vektor_y));
    R_Vektor_x := R_Vektor_x / R_Vektor_Laenge;
    R_Vektor_y := R_Vektor_y / R_Vektor_Laenge;
  end;

  {Berechnungen zur Punktdefinition}

  R_Vektor_x_Int := Round(R_Vektor_x * Laenge);
  R_Vektor_y_Int := Round(R_Vektor_y * Laenge);
  L_Vektor_x_Int := Round(-R_Vektor_y * Breite);
  L_Vektor_y_Int := Round(R_Vektor_x * Breite);
  R_Vektor_x_mal_Laenge := Round(R_Vektor_x * Laenge * (1 - Pfeil_SpitzenLaenge));
  R_Vektor_y_mal_Laenge := Round(R_Vektor_y * Laenge * (1 - Pfeil_SpitzenLaenge));

  {Diese Berechnungen in die Punktdefinition}

  if Drehpunkt then
  begin
    P1.x := P1.x - R_Vektor_x_Int div 2;
    P1.y := P1.y - R_Vektor_y_Int div 2;
  end;

  Punkt[0].x := P1.x - L_Vektor_x_Int;
  Punkt[0].y := P1.y - L_Vektor_y_Int;
  Punkt[1].x := P1.x + L_Vektor_x_Int;
  Punkt[1].y := P1.y + L_Vektor_y_Int;
  Punkt[2].x := P1.x + L_Vektor_x_Int + R_Vektor_x_mal_Laenge;
  Punkt[2].y := P1.y + L_Vektor_y_Int + R_Vektor_y_mal_Laenge;
  Punkt[3].x := P1.x + R_Vektor_x_Int;
  Punkt[3].y := P1.y + R_Vektor_y_Int;
  Punkt[4].x := P1.x - L_Vektor_x_Int + R_Vektor_x_mal_Laenge;
  Punkt[4].y := P1.y - L_Vektor_y_Int + R_Vektor_y_mal_Laenge;

  {evtl. spiegeln}

  if Breite < 0 then {Kommentar: Pfeil spiegeln}
    for i := 0 to 4 do
    begin
      punkt[i].x := 2 * p1.x + R_Vektor_x_Int - punkt[i].x;
      punkt[i].y := 2 * p1.y + R_Vektor_y_Int - punkt[i].y;
    end;{&TU47:}

  {Und zeichnen ...}

  SetPolyFillMode(DC, Winding);
  Polygon(DC, Punkt, 5);

  SelectObject(DC, AlterPinsel);
  SelectObject(DC, AlterStift);
  DeleteObject(Stift);
  DeleteObject(Pinsel);
end;{Zeichne_Pfeil_OhneEcke}

{&TU19: Und nun die neue Bereichsfunktion zu Pfeil_OhneEcke}
function GetPfeilOhneEckeRegion(P1, P2: TPoint; Drehpunkt: Boolean; Breite, Laenge: Real48): HRgn;
var
  Punkt: array[0..4] of TPoint;
  R_Vektor_x, R_Vektor_y, R_Vektor_Laenge: Real48;
  R_Vektor_x_Int, R_Vektor_y_Int, L_Vektor_x_Int, L_Vektor_y_Int,
  R_Vektor_x_mal_Laenge, R_Vektor_y_mal_Laenge, i: Integer;
begin{GetPfeilOhneEckeRegion}

  {Dieser Teil berechnet das Lot}

  if P1.x = P2.x then
  begin{ Fuﬂ waagrecht }
    R_Vektor_x := 0;
    if P2.y < P1.y then R_Vektor_y := -1 
    else R_Vektor_y := 1;
  end 
  else if P1.y = P2.y then
  begin{ Fuﬂ senkreckt }
    R_Vektor_y := 0;
    if P2.x < P1.x then R_Vektor_x := -1 
    else R_Vektor_x := 1;
  end 
  else
  begin{ Fuﬂ schief }
    R_Vektor_x := P2.x - P1.x;{ Richtungsvektor der Geraden }
    R_Vektor_y := P2.y - P1.y;
    R_Vektor_Laenge := Sqrt(Sqr(R_Vektor_x) + Sqr(R_Vektor_y));
    R_Vektor_x := R_Vektor_x / R_Vektor_Laenge;
    R_Vektor_y := R_Vektor_y / R_Vektor_Laenge;
  end;

  {Berechnungen zur Punktdefinition}

  R_Vektor_x_Int := Round(R_Vektor_x * Laenge);
  R_Vektor_y_Int := Round(R_Vektor_y * Laenge);
  L_Vektor_x_Int := Round(-R_Vektor_y * Breite);
  L_Vektor_y_Int := Round(R_Vektor_x * Breite);
  R_Vektor_x_mal_Laenge := Round(R_Vektor_x * Laenge * (1 - Pfeil_SpitzenLaenge));
  R_Vektor_y_mal_Laenge := Round(R_Vektor_y * Laenge * (1 - Pfeil_SpitzenLaenge));

  {Diese Berechnungen in die Punktdefinition}

  if Drehpunkt then
  begin
    P1.x := P1.x - R_Vektor_x_Int div 2;
    P1.y := P1.y - R_Vektor_y_Int div 2;
  end;

  Punkt[0].x := P1.x - L_Vektor_x_Int;
  Punkt[0].y := P1.y - L_Vektor_y_Int;
  Punkt[1].x := P1.x + L_Vektor_x_Int;
  Punkt[1].y := P1.y + L_Vektor_y_Int;
  Punkt[2].x := P1.x + L_Vektor_x_Int + R_Vektor_x_mal_Laenge;
  Punkt[2].y := P1.y + L_Vektor_y_Int + R_Vektor_y_mal_Laenge;
  Punkt[3].x := P1.x + R_Vektor_x_Int;
  Punkt[3].y := P1.y + R_Vektor_y_Int;
  Punkt[4].x := P1.x - L_Vektor_x_Int + R_Vektor_x_mal_Laenge;
  Punkt[4].y := P1.y - L_Vektor_y_Int + R_Vektor_y_mal_Laenge;

  if Breite < 0 then {Kommentar: Pfeil spiegeln}
    for i := 0 to 4 do
    begin
      punkt[i].x := 2 * p1.x + R_Vektor_x_Int - punkt[i].x;
      punkt[i].y := 2 * p1.y + R_Vektor_y_Int - punkt[i].y;
    end;{&TU47:}

  GetPfeilOhneEckeRegion := CreatePolygonRgn(Punkt, 5,Winding);
end;{GetPfeilOhneEckeRegion}

{&TU38: Zeichenroutine f¸r die dritte Darstellung des Typs Pfeil_Neu}
procedure Zeichne_Pfeil_HalbeSpitze(DC: HDC; P1, P2: TPoint; Breite, Laenge: Real48;
  Drehpunkt: Boolean; L_Farbe, F_Farbe: TcoloR);
var
  Stift, AlterStift: HPen;
  Pinsel, AlterPinsel: HBrush;
  Punkt: array[0..3] of TPoint;
  LogPinsel: TLogbrush;
  R_Vektor_x, R_Vektor_y, R_Vektor_Laenge: Real48;
  R_Vektor_x_Int, R_Vektor_y_Int, L_Vektor_x_Int, L_Vektor_y_Int, i: Integer;
begin{Zeichne_Pfeil_HalbeSpitze}

  stift := createpen(temp_linienmuster, temp_liniendicke, l_farbe);{&SB102: ge‰ndert}
  if f_farbe = f_keine then logpinsel.lbstyle := bs_null 
  else logpinsel.lbstyle := bs_solid;

  LogPinsel.LBColor := F_Farbe;
  Pinsel := CreateBrushIndirect(LogPinsel);
  AlterStift := SelectObject(DC, Stift);
  AlterPinsel := SelectObject(DC, Pinsel);

  {Dieser Teil berechnet das Lot}

  if P1.x = P2.x then
  begin{ Fuﬂ waagrecht }
    R_Vektor_x := 0;
    if P2.y < P1.y then R_Vektor_y := -1 
    else R_Vektor_y := 1;
  end 
  else if P1.y = P2.y then
  begin{ Fuﬂ senkreckt }
    R_Vektor_y := 0;
    if P2.x < P1.x then R_Vektor_x := -1 
    else R_Vektor_x := 1;
  end 
  else
  begin{ Fuﬂ schief }
    R_Vektor_x := P2.x - P1.x;{ Richtungsvektor der Geraden }
    R_Vektor_y := P2.y - P1.y;
    R_Vektor_Laenge := Sqrt(Sqr(R_Vektor_x) + Sqr(R_Vektor_y));
    R_Vektor_x := R_Vektor_x / R_Vektor_Laenge;
    R_Vektor_y := R_Vektor_y / R_Vektor_Laenge;
  end;

  {Berechnungen zur Punktdefinition}

  R_Vektor_x_Int := Round(R_Vektor_x * Laenge);
  R_Vektor_y_Int := Round(R_Vektor_y * Laenge);
  L_Vektor_x_Int := Round(-R_Vektor_y * Breite);
  L_Vektor_y_Int := Round(R_Vektor_x * Breite);

  {Diese Berechnungen in die Punktdefinition}

  if Drehpunkt then
  begin
    P1.x := P1.x - R_Vektor_x_Int div 2;
    P1.y := P1.y - R_Vektor_y_Int div 2;
  end;

  Punkt[0].x := P1.x - L_Vektor_x_Int;
  Punkt[0].y := P1.y - L_Vektor_y_Int;
  Punkt[1].x := P1.x + L_Vektor_x_Int;
  Punkt[1].y := P1.y + L_Vektor_y_Int;
  Punkt[2].x := P1.x + L_Vektor_x_Int + Round(R_Vektor_x * Laenge * (1 - Pfeil_SpitzenLaenge));
  Punkt[2].y := P1.y + L_Vektor_y_Int + Round(R_Vektor_y * Laenge * (1 - Pfeil_SpitzenLaenge));
  Punkt[3].x := P1.x - L_Vektor_x_Int + R_Vektor_x_Int;
  Punkt[3].y := P1.y - L_Vektor_y_Int + R_Vektor_y_Int;{&TU44:}

  {evtl. spiegeln}

  if Breite < 0 then {Kommentar: Pfeil spiegeln}
    for i := 0 to 3 do
    begin
      punkt[i].x := 2 * p1.x + R_Vektor_x_Int - punkt[i].x;
      punkt[i].y := 2 * p1.y + R_Vektor_y_Int - punkt[i].y;
    end;{&TU47:}

  {Und zeichnen ...}

  SetPolyFillMode(DC, Winding);
  Polygon(DC, Punkt, 4);

  SelectObject(DC, AlterPinsel);
  SelectObject(DC, AlterStift);
  DeleteObject(Stift);
  DeleteObject(Pinsel);
end;{Zeichne_Pfeil_HalbeSpitze}

{&TU38:}
function GetPfeilHalbeSpitzeRgn(P1, P2: TPoint; Drehpunkt: Boolean; Breite, Laenge: Real48): HRgn;
var
  Punkt: array[0..3] of TPoint;
  R_Vektor_x, R_Vektor_y, R_Vektor_Laenge: Real48;
  R_Vektor_x_Int, R_Vektor_y_Int, L_Vektor_x_Int, L_Vektor_y_Int, i: Integer;
begin{GetPfeilHalbeSpitzeRgn}
  if P1.x = P2.x then
  begin{ Fuﬂ waagrecht }
    R_Vektor_x := 0;
    if P2.y < P1.y then R_Vektor_y := -1 
    else R_Vektor_y := 1;
  end 
  else if P1.y = P2.y then
  begin{ Fuﬂ senkreckt }
    R_Vektor_y := 0;
    if P2.x < P1.x then R_Vektor_x := -1 
    else R_Vektor_x := 1;
  end 
  else
  begin{ Fuﬂ schief }
    R_Vektor_x := P2.x - P1.x;{ Richtungsvektor der Geraden }
    R_Vektor_y := P2.y - P1.y;
    R_Vektor_Laenge := Sqrt(Sqr(R_Vektor_x) + Sqr(R_Vektor_y));
    R_Vektor_x := R_Vektor_x / R_Vektor_Laenge;
    R_Vektor_y := R_Vektor_y / R_Vektor_Laenge;
  end;

  {Berechnungen zur Punktdefinition}

  R_Vektor_x_Int := Round(R_Vektor_x * Laenge);
  R_Vektor_y_Int := Round(R_Vektor_y * Laenge);
  L_Vektor_x_Int := Round(-R_Vektor_y * Breite);
  L_Vektor_y_Int := Round(R_Vektor_x * Breite);

  {Diese Berechnungen in die Punktdefinition}

  if Drehpunkt then
  begin
    P1.x := P1.x - R_Vektor_x_Int div 2;
    P1.y := P1.y - R_Vektor_y_Int div 2;
  end;

  Punkt[0].x := P1.x - L_Vektor_x_Int;
  Punkt[0].y := P1.y - L_Vektor_y_Int;
  Punkt[1].x := P1.x + L_Vektor_x_Int;
  Punkt[1].y := P1.y + L_Vektor_y_Int;
  Punkt[2].x := P1.x + L_Vektor_x_Int + Round(R_Vektor_x * Laenge * (1 - Pfeil_SpitzenLaenge));
  Punkt[2].y := P1.y + L_Vektor_y_Int + Round(R_Vektor_y * Laenge * (1 - Pfeil_SpitzenLaenge));
  Punkt[3].x := P1.x - L_Vektor_x_Int + R_Vektor_x_Int;
  Punkt[3].y := P1.y - L_Vektor_y_Int + R_Vektor_y_Int;{&TU44:}

  if Breite < 0 then {Kommentar: Pfeil spiegeln}
    for i := 0 to 3 do
    begin
      punkt[i].x := 2 * p1.x + R_Vektor_x_Int - punkt[i].x;
      punkt[i].y := 2 * p1.y + R_Vektor_y_Int - punkt[i].y;
    end;{&TU47:}

  GetPfeilHalbeSpitzeRgn := CreatePolygonRgn(Punkt, 4,Winding);
end;{GetPfeilHalbeSpitzeRgn}

procedure zeichne_Uhr(DC: HDC; position1, position2: Tpoint; l_farbe, f_farbe: TcoloR; r: Integer);
var
  stift, alterstift: hpen;
  pinsel, alterpinsel: hbrush;
  lopin: TLogbrush;
  Box: TRect;
begin{zeichne_Uhr}
  lopin.lbstyle := bs_hollow;
  lopin.lbcolor := f_farbe;
  pinsel := createbrushindirect(lopin);

  stift := createpen(temp_linienmuster, temp_liniendicke, l_farbe);{&SB102: ge‰ndert}

  alterstift := selectobject(DC, stift);
  alterpinsel := selectobject(DC, Pinsel);
  {  rechteck(position1.x-r,position1.y-r,position1.x+r,position1.y+r,recht);}

  {&TU21: Diese Umwandlung kostet weniger Zeit:}

  Box.Left := Position1.x - r;
  Box.Top := Position1.y - r;
  Box.Right := Position1.x + r;
  Box.Bottom := Position1.y + r;

  ellipse(DC, Box.Left, Box.Top, Box.Right, Box.Bottom);{&TU21: Neue Namen}

  selectobject(DC, alterpinsel);
  selectobject(DC, alterstift);
  deleteobject(Stift);
  deleteobject(pinsel);

  stift := createpen(temp_linienmuster, temp_liniendicke, l_farbe);{&SB102: ge‰ndert}
  if f_farbe = f_keine then lopin.lbstyle := bs_null
  else lopin.lbstyle := bs_solid;

  lopin.lbcolor := f_farbe;
  pinsel := createbrushindirect(lopin);
  alterstift := selectobject(DC, stift);
  alterpinsel := selectobject(DC, Pinsel);

  if position2.x - 1 = position1.x - 1 then
  begin
    moveto(dc, Position1.x - 1, position1.y);
    lineto(dc, Position1.x - 1, Box.Top);
  end
  else
	 	pie(DC, Box.Left, Box.Top, Box.Right, Box.Bottom,
  	  Position2.x - 1, Position2.y, Position1.x - 1, Box.Top);{&TU21: Auch hier}

  selectobject(DC, alterpinsel);
  selectobject(DC, alterstift);
  deleteobject(Stift);
  deleteobject(pinsel);
end;{zeichne_Uhr}


procedure zeichne_text(DC: HDC; position: Tpoint; Text: PChar; l_farbe: TcoloR);
  {&TU22: CONST Hoehe: In den Konstanten-Deklarationsteil, heiﬂt nun Text_Hoehe }
begin{&CK7b: Implementation nach ZEICHNE_TEXT_PT verschoben}
  zeichne_text_pt(DC, position, Text, l_farbe, text_hoehe, ta_left, False);
end;

{&CK7c: neue Prozedur. Im wesentlichen das alte ZEICHNE_TEXT.}
function zeichne_text_pt(DC: HDC; position: Tpoint; Text: PChar; l_farbe: TcoloR;
  hoehe: Integer; flags: Word; dick: Boolean): Longint;{&SB2: es wird die Texthˆhe und -breite in dem
						Longint-Wert zur¸ckgegeben --> gettextextent}
var 
  stift, alterstift: HFont;
  mylogfont: TLogfont;
  textgroesse: tsize;
begin{zeichne_text_pt}
  with mylogfont do
  begin
    lfHeight := Hoehe;
    lfWidth := 0;
    lfEscapement := 0;
    lfOrientation := 0;
    if dick then lfWeight := fw_bold{&CK7d:flexibler als ZEICHNE_TEXT}
    else lfWeight := fw_normal;
    lfItalic := 0;
    lfUnderline := 0;
    lfStrikeOut := 0;
    lfCharSet := ANSI_CharSet;
    lfOutPrecision := Out_Default_Precis;
    lfClipPrecision := Clip_Default_Precis;
    if lfHeight > 25 then lfQuality := Proof_Quality{&CK7e:flexibler als ZEICHNE_TEXT}
    else lfQuality := Default_Quality;
    lfPitchAndFamily := Variable_Pitch or ff_Swiss;
    StrCopy(@lfFaceName, 'Arial');
  end;
  stift := CreateFontIndirect(mylogfont);
  alterstift := selectobject(DC, stift);
  settextalign(DC, flags);
  settextcolor(DC, l_farbe);
  if pakmaform.global_zwischenspeichern then setbkmode(dc, transparent)
  else setbkmode(dc, opaque);
  textout(DC, position.x, position.y, Text, strlen(Text));

  gettextextentpoint32(dc, Text, strlen(Text), textgroesse);{&SB2: neu}
  zeichne_text_pt := textgroesse.cx + textgroesse.cy * textbreite_div;

  selectobject(DC, alterstift);
  deleteobject(stift);
end;{zeichne_text_pt}


procedure zeichne_zahl(DC: HDC; startpos, endpos: TPoint; wert: Real48;
  l_farbe: TcoloR; var breite: Integer; art: TGrossEigenRec;
  var derStiftRec: TLogFont; var DieZahlPos: TPoint);
var 
  Text, HilfsText{,t1,t2}: shortstring;
  sstr: array[0..255] of Char;
  Altstift, Stift: HPen;
  {mainfontrec : TLogFont;} {&TU23: Diese Variable wird nicht benˆtigt}
  hoehe: Integer;
  textgroesse: tsize;
begin{Zeichne_zahl}
  hoehe := abs(startpos.y - endpos.y);


  with DerStiftRec{MainFontRec} do
  {&TU23: Direkt in die ¸bergebene Var-Variable schreiben}
  begin
    lfHeight := hoehe;
    lfWidth := 0;
    lfEscapement := 0;
    lfOrientation := 0;
    lfWeight := fw_bold;
    lfItalic := 0;
    lfUnderline := 0;
    lfStrikeOut := 0;
    lfCharSet := ANSI_CharSet;
    lfOutPrecision := Out_Default_Precis;
    lfClipPrecision := Clip_Default_Precis;
    lfQuality := Proof_Quality;
    lfPitchAndFamily := Fixed_Pitch or FF_Roman;{Variable_Pitch or FF_Roman;}
    StrCopy(lfFaceName, 'COURIER NEW');{Arial}
  end;
  {derstiftrec := MainFontRec;} {&TU23: Die Zuweisung gespart}
  Stift := CreateFontIndirect(DerStiftRec{MainFontRec});{&TU23: Und hier ausgetauscht}
  Altstift := SelectObject(DC, Stift);
  settextcolor(DC, l_farbe);

{&TU25: Die folgenden, etwas schneller ausf¸hrbaren Programmzeilen ersetzen den auskommentierten
         Code darunter. Auﬂerdem wurde das Aussehen geringf¸gig korrigiert und auf eine sorgf‰ltigere
         Differenzierung zwischen den Typen shortstring und Array of Char geachtet !!!}

  {Den Text zusammensetzen ...}

	Text := ' ' + StrPas(Art.Kommentar);
	if Length(Text) <> 1 then Text := Text + ' ';
  if Art.FormatTyp = BezZahl then Text := Text + GetOnlyVarName(StrPas(Art.Variable)) + ' = ';

  {..., Berechnung der Koordinaten f¸r's schnellzeichnen, ...}

  StrPCopy(SStr, Text);{&CK-}

  GetTextExtentpoint32(DC, SStr, StrLen(SStr), textgroesse);
  DieZahlPos.x := StartPos.x + textgroesse.cx;
  DieZahlPos.y := StartPos.y;

  {..., weiter zusammenstzen, ...}

  Str(Wert: Art.FeldGroesse: Art.NachKomma, HilfsText);
{%PK diese Zeile schneidet zu lange Zahlen ab, da zu Programmstart
 meiﬂt ganz lange krumme Zahlen an den Stellen auf die die Pointer verweisen sind }
  if length(hilfstext) > art.Feldgroesse then Delete(Hilfstext, art.Feldgroesse, length(Hilfstext));
  Text := Text + HilfsText + ' ';
  HilfsText := Trim(StrPas(Art.Einheit));{&TU26: Einheiten auch ge-Trim-t;
                            ACHTUNG: All diese Trim's sollten bei der Eingabe(!!!) vorgenommen werden}
  if Length(HilfsText) <> 0 then Text := Text + HilfsText + ' ';
  StrPCopy(SStr, Text);

  {... und ausgeben}

  GetTextExtentpoint32(DC, SStr, StrLen(SStr), textgroesse);
  Breite := textgroesse.cx;
  SetTextAlign(DC, ta_Left and ta_Top);
  TextOut(DC, StartPos.x, StartPos.y, SStr, StrLen(SStr));

{
 Kommentar: Zun‰chst Kommentar und Variablenname schreiben:
 settextalign(DC,ta_left);
 Kommentar: t1 := trim(art.kommentar);
 strpcopy(sstr,trim(art.kommentar)); }{&TU24: Variable t1 durch direkten Argumenteinsatz erspart}
{ textout(DC,startpos.x,startpos.y,sstr,strlen(sstr));
 breite := Loword(gettextextent(DC,sstr,strlen(sstr)));

 IF art.formattyp = bezzahl THEN
 BEGIN
  Kommentar: t2 := concat(trim(strpas(art.variable)),' = ');
  strpcopy(sstr,concat(trim(strpas(art.variable)),' = '));} {&TU24:}
{  textout(DC,startpos.x+breite,startpos.y,sstr,strlen(sstr));
  breite := breite+Loword(gettextextent(DC,sstr,strlen(sstr)));
 END;

 Kommentar: Und jetzt Zahlenwert und Einheit:
 settextalign(DC,ta_right  ) ;
 str(wert : art.feldgroesse: art.nachkomma,text);

 Kommentar: Zun‰chst wird nur die Position der Zahl selbst festgelegt:
 strpcopy(sstr,text);
 DieZahlpos.x := startpos.x+breite+Loword(gettextextent(DC,sstr,strlen(sstr)));
 DieZahlpos.y := startpos.y;

 text := text +' '+ art.einheit;
 strpcopy(sstr,text);
 breite := breite+Loword(gettextextent(DC,sstr,strlen(sstr)));

 textout(DC,startpos.x+breite,startpos.y,sstr,strlen(sstr));}


  SelectObject(DC, Altstift);
  deleteobject(stift);
end;{Zeichne_zahl}

procedure Zeichne_Zahl_Schnell(DC: HDC; wert: Real48; Ort: Tpoint; art: TGrossEigenRec; l_farbe: TcoloR; EinStift: HPen);
var 
  alterstift: HPen;
  Text: shortstring;
  sstr: array[0..255] of Char;
begin{Zeichne_Zahl_schnell}
  alterstift := selectObject(DC, EinStift);
  { settextalign(DC,ta_right);} {&TU25: Wegen ƒnderungen an Zeichne_Zahl}
  str(wert: art.feldgroesse: art.nachkomma, Text);
  strpcopy(sstr, Text);
  { textout(DC,ort.x,ort.y,sstr,strlen(sstr));}
  SetTextAlign(DC, ta_Left and ta_Top);
  settextcolor(DC, l_farbe);
	textout(DC, ort.x, ort.y, sstr, art.feldgroesse);
  { settextalign(DC,ta_left);} {&TU25:}
  selectobject(DC, alterstift);
end;{Zeichne_Zahl_schnell}

{&TU28: Die n‰chste Prozedur wurde etwas optimiert}
procedure Zeichne_Rahmen(DC: HDC; x1, y1, x2, y2, modus: Integer; farbe: TcoloR);
{const RB   = 3;
			LE   = 15;} {&TU27: In Const verschoben und in Rahmen_Breite und Rahmen_EckenLaenge umbenannt}
var 
  neupinsel, alterpinsel, neubrush, alterbrush: HBrush;
  ecke: array[0..5] of TPoint;{&TU28: Ein Punkt weniger reicht auch}
  x1_aussen, y1_aussen, x2_aussen, y2_aussen: Integer;{&TU28: Neue Variablen sparen Berechnungen}
  lopin: tlogbrush;
begin{Zeichne_Rahmen}
  x1_aussen := x1 - Rahmen_Breite;{&TU28:Hier definieren ...}
  x2_aussen := x2 + Rahmen_Breite;
  y1_aussen := y1 - Rahmen_Breite;
  y2_aussen := y2 + Rahmen_Breite;
  case modus of
    0:
    begin
      neubrush := getstockobject(white_brush);
      alterbrush := selectobject(DC, neubrush);
      neupinsel := getstockobject(white_pen);
      alterpinsel := selectobject(DC, neupinsel);
    end;
    1:
    begin
      lopin.lbcolor := farbe;
      lopin.lbstyle := bs_solid;
      neubrush := createbrushindirect(lopin);
      alterbrush := selectobject(DC, neubrush);
      neupinsel := getstockobject(black_pen);
      alterpinsel := selectobject(DC, neupinsel);
    end;
  end;
  {Vorbereitung}
  Dec(y2);
  Dec(x2);
  {Seitenteile}
  Rectangle(DC, x1_aussen, y1_aussen + Rahmen_EckenLaenge, x1 + 1,y2_aussen - Rahmen_EckenLaenge);{Links}
  Rectangle(DC, x2, y1_aussen + Rahmen_EckenLaenge, x2_aussen, y2_aussen - Rahmen_EckenLaenge);{Rechts}
  Rectangle(DC, x1_aussen + Rahmen_EckenLaenge, y1_aussen, x2_aussen - Rahmen_EckenLaenge, y1 + 1);{Oben}
  Rectangle(DC, x1_aussen + Rahmen_EckenLaenge, y2, x2_aussen - Rahmen_EckenLaenge, y2_aussen);{Unten}
  {Vorbereitung}
  Dec(y2_aussen);
  Dec(x2_aussen);{&TU28: Die Dec-Befehle eingef¸hrt und etwas umsortiert}
  {Ecke Links oben :}
  ecke[0].x := x1_aussen;
  ecke[0].y := y1_aussen;
  ecke[1].x := x1_aussen;
  ecke[1].y := y1_aussen + Rahmen_EckenLaenge;{ 0     5 }
  ecke[2].x := x1;
  ecke[2].y := y1_aussen + Rahmen_EckenLaenge;{   3   4 }
  ecke[3].x := x1;
  ecke[3].y := y1;{         }
  ecke[4].x := x1_aussen + Rahmen_EckenLaenge;
  ecke[4].y := y1;{ 1 2     }
  ecke[5].x := x1_aussen + Rahmen_EckenLaenge;
  ecke[5].y := y1_aussen;
  {  ecke[6].x := x1    ; ecke[6].y := y1;} {&TU28: Neue Var's eingesetzt}
  Polygon(DC, ecke, 6);{&TU28: Ein Pkt weniger}
  {Ecke Links unten :}
  ecke[0].x := x1_aussen;
  ecke[0].y := y2_aussen;
  ecke[1].x := x1_aussen + Rahmen_EckenLaenge;
  ecke[1].y := y2_aussen;{ 5 4      }
  ecke[2].x := x1_aussen + Rahmen_EckenLaenge;
  ecke[2].y := y2;{          }
  ecke[3].x := x1;
  ecke[3].y := y2;{   3    2 }
  ecke[4].x := x1;
  ecke[4].y := y2_aussen - Rahmen_EckenLaenge;{ 0      1 }
  ecke[5].x := x1_aussen;
  ecke[5].y := y2_aussen - Rahmen_EckenLaenge;
  {  ecke[6].x := x1    ; ecke[6].y := y2-1;} {&TU28: Neue Var's}
  Polygon(DC, ecke, 6);{&TU28: Pkt weniger}
  {Ecke rechts unten :}
  ecke[0].x := x2_aussen;
  ecke[0].y := y2_aussen;
  ecke[1].x := x2_aussen - Rahmen_EckenLaenge;
  ecke[1].y := y2_aussen;{      4 5 }
  ecke[2].x := x2_aussen - Rahmen_EckenLaenge;
  ecke[2].y := y2;{          }
  ecke[3].x := x2;
  ecke[3].y := y2;{ 2    3   }
  ecke[4].x := x2;
  ecke[4].y := y2_aussen - Rahmen_EckenLaenge;{ 1      0 }
  ecke[5].x := x2_aussen;
  ecke[5].y := y2_aussen - Rahmen_EckenLaenge;
  {  ecke[6].x := x2    ; ecke[6].y := y2;} {&TU28: Neue Var's}
  polygon(DC, ecke, 6);{&TU28: Pkt weniger}
  {Ecke rechts oben :}
  ecke[0].x := x2_aussen;
  ecke[0].y := y1_aussen;
  ecke[1].x := x2_aussen - Rahmen_EckenLaenge;
  ecke[1].y := y1_aussen;{ 1      0 }
  ecke[2].x := x2_aussen - Rahmen_EckenLaenge;
  ecke[2].y := y1;{ 2    3   }
  ecke[3].x := x2;
  ecke[3].y := y1;{          }
  ecke[4].x := x2;
  ecke[4].y := y1_aussen + Rahmen_EckenLaenge;{      4 5 }
  ecke[5].x := x2_aussen;
  ecke[5].y := y1_aussen + Rahmen_EckenLaenge;
  {  ecke[6].x := x2    ; ecke[6].y := y1;} {&TU28: Neue Var's}
  Polygon(DC, ecke, 6);{&TU28: Pkt weniger}

  selectobject(DC, alterbrush);
  selectobject(DC, alterpinsel);
  deleteobject(neubrush);
  deleteobject(neupinsel);
end;{Zeichne_Rahmen}

function pruefe_bereich(Punkt: Tpoint; x1, y1, x2, y2: Integer): TBereichsArt;
{const RB = 3;
      LE = 15;} {&TU27: siehe Zeichne_Rahmen}
var 
  recht: TRect;
  ecke: array[0..5] of TPoint;{&TU28: Pkt weniger}
  reg: HRgn;
  x1_aussen, x2_aussen, y1_aussen, y2_aussen: Integer;
begin{pruefe_bereich}
  pruefe_bereich := nichts;
  x1_aussen := x1 - Rahmen_Breite;
  x2_aussen := x2 + Rahmen_Breite;
  y1_aussen := y1 - Rahmen_Breite;
  y2_aussen := y2 + Rahmen_Breite;
  Setrect(recht, x1 + Rahmen_Breite, y1 + Rahmen_Breite, x2 - Rahmen_Breite, y2 - Rahmen_Breite);
  if not ptInRect(recht, punkt) then
  begin{Pr¸fung lohnt}
    setrect(recht, x1_aussen, y1_aussen + Rahmen_EckenLaenge, x1 + 1,y2_aussen - Rahmen_EckenLaenge);{Links}
    if ptinrect(recht, punkt) then
    begin
      pruefe_bereich := in_l;
      exit;
    end;

    setrect(recht, x2 - 1,y1_aussen + Rahmen_EckenLaenge, x2_aussen, y2_aussen - Rahmen_EckenLaenge);{Rechts}
    if ptinrect(recht, punkt) then
    begin
      pruefe_bereich := in_r;
      exit;
    end;

    setrect(recht, x1_aussen + Rahmen_EckenLaenge, y1_aussen, x2_aussen - Rahmen_EckenLaenge, y1 + 1);{Oben}
    if ptinrect(recht, punkt) then
    begin
      pruefe_bereich := in_o;
      exit;
    end;

    setrect(recht, x1_aussen + Rahmen_EckenLaenge, y2 - 1,x2_aussen - Rahmen_EckenLaenge, y2_aussen);{Unten}
    if ptinrect(recht, punkt) then
    begin
      pruefe_bereich := in_u;
      exit;
    end;

{y2 := y2 -1;
  x2 := x2 -1;}

    {&TU28: Schneller:}
    {Vorbereitung}

    Dec(y2);
    Dec(x2);
    Dec(y2_aussen);
    Dec(x2_aussen);

    {&TU28: Im folgenden die Ecken aus Zeichne_Rehmen kopiert}

    {Ecke Links oben :}
{  ecke[0].x := x1    ; ecke[0].y := y1;
  ecke[1].x := x1    ; ecke[1].y := y1+Rahmen_EckenLaenge;
  ecke[2].x := x1+Rahmen_Breite ; ecke[2].y := y1+Rahmen_EckenLaenge;
  ecke[3].x := x1+Rahmen_Breite ; ecke[3].y := y1+Rahmen_Breite;
	ecke[4].x := x1+Rahmen_EckenLaenge ; ecke[4].y := y1+Rahmen_Breite;
  ecke[5].x := x1+Rahmen_EckenLaenge ; ecke[5].y := y1;
  ecke[6].x := x1    ; ecke[6].y := y1;}

    ecke[0].x := x1_aussen;
    ecke[0].y := y1_aussen;
    ecke[1].x := x1_aussen;
    ecke[1].y := y1_aussen + Rahmen_EckenLaenge;{ 0     5 }
    ecke[2].x := x1;
    ecke[2].y := y1_aussen + Rahmen_EckenLaenge;{   3   4 }
    ecke[3].x := x1;
    ecke[3].y := y1;{         }
    ecke[4].x := x1_aussen + Rahmen_EckenLaenge;
    ecke[4].y := y1;{ 1 2     }
    ecke[5].x := x1_aussen + Rahmen_EckenLaenge;
    ecke[5].y := y1_aussen;

    Reg := createpolygonRgn(ecke, 7,winding);
    if ptinRegion(Reg, punkt.x, punkt.y) then
    begin
      pruefe_bereich := in_lo;
      deleteobject(Reg);{&CK8a:wÅrde anderswo nicht mehr gelîscht!}
      exit;
    end;
    deleteobject(Reg);

    {Ecke rechts unten :}
{ecke[0].x := x2    ; ecke[0].y := y2;
  ecke[1].x := x2-Rahmen_EckenLaenge ; ecke[1].y := y2;
  ecke[2].x := x2-Rahmen_EckenLaenge ; ecke[2].y := y2-Rahmen_Breite;
  ecke[3].x := x2-Rahmen_Breite ; ecke[3].y := y2-Rahmen_Breite;
  ecke[4].x := x2-Rahmen_Breite ; ecke[4].y := y2-Rahmen_EckenLaenge;
  ecke[5].x := x2    ; ecke[5].y := y2-Rahmen_EckenLaenge;
  ecke[6].x := x2    ; ecke[6].y := y2;}

    ecke[0].x := x2_aussen;
    ecke[0].y := y2_aussen;
    ecke[1].x := x2_aussen - Rahmen_EckenLaenge;
    ecke[1].y := y2_aussen;{      4 5 }
    ecke[2].x := x2_aussen - Rahmen_EckenLaenge;
    ecke[2].y := y2;{          }
    ecke[3].x := x2;
    ecke[3].y := y2;{ 2    3   }
    ecke[4].x := x2;
    ecke[4].y := y2_aussen - Rahmen_EckenLaenge;{ 1      0 }
    ecke[5].x := x2_aussen;
    ecke[5].y := y2_aussen - Rahmen_EckenLaenge;

    Reg := createpolygonRgn(ecke, 7,winding);
    if ptinRegion(Reg, punkt.x, punkt.y) then
    begin
      pruefe_bereich := in_ru;
      deleteobject(Reg);{&CK8b:wÅrde anderswo nicht mehr gelîscht!}
      exit;
    end;
    deleteobject(Reg);

    {Ecke rechts oben :}
{ecke[0].x := x2    ; ecke[0].y := y1;
  ecke[1].x := x2-Rahmen_EckenLaenge ; ecke[1].y := y1;
  ecke[2].x := x2-Rahmen_EckenLaenge ; ecke[2].y := y1+Rahmen_Breite;
  ecke[3].x := x2-Rahmen_Breite ; ecke[3].y := y1+Rahmen_Breite;
  ecke[4].x := x2-Rahmen_Breite ; ecke[4].y := y1+Rahmen_EckenLaenge;
  ecke[5].x := x2    ; ecke[5].y := y1+Rahmen_EckenLaenge;
  ecke[6].x := x2    ; ecke[6].y := y1;}

    ecke[0].x := x2_aussen;
    ecke[0].y := y1_aussen;
    ecke[1].x := x2_aussen - Rahmen_EckenLaenge;
    ecke[1].y := y1_aussen;{ 1      0 }
    ecke[2].x := x2_aussen - Rahmen_EckenLaenge;
    ecke[2].y := y1;{ 2    3   }
    ecke[3].x := x2;
    ecke[3].y := y1;{          }
    ecke[4].x := x2;
    ecke[4].y := y1_aussen + Rahmen_EckenLaenge;{      4 5 }
    ecke[5].x := x2_aussen;
    ecke[5].y := y1_aussen + Rahmen_EckenLaenge;

    Reg := createpolygonRgn(ecke, 7,winding);
    if ptinRegion(Reg, punkt.x, punkt.y) then
    begin
      pruefe_bereich := in_ro;
      deleteobject(Reg);{&CK8c:wÅrde anderswo nicht mehr gelîscht!}
      exit;
    end;
    deleteobject(Reg);

    {Ecke Links unten :}
{ecke[0].x := x1    ; ecke[0].y := y2;
  ecke[1].x := x1+Rahmen_EckenLaenge ; ecke[1].y := y2;
  ecke[2].x := x1+Rahmen_EckenLaenge ; ecke[2].y := y2-Rahmen_Breite;
  ecke[3].x := x1+Rahmen_Breite ; ecke[3].y := y2-Rahmen_Breite;
  ecke[4].x := x1+Rahmen_Breite ; ecke[4].y := y2-Rahmen_EckenLaenge;
  ecke[5].x := x1    ; ecke[5].y := y2-Rahmen_EckenLaenge;
  ecke[6].x := x1    ; ecke[6].y := y2-1;}

    ecke[0].x := x1_aussen;
    ecke[0].y := y2_aussen;
    ecke[1].x := x1_aussen + Rahmen_EckenLaenge;
    ecke[1].y := y2_aussen;{ 5 4      }
    ecke[2].x := x1_aussen + Rahmen_EckenLaenge;
    ecke[2].y := y2;{          }
    ecke[3].x := x1;
    ecke[3].y := y2;{   3    2 }
    ecke[4].x := x1;
    ecke[4].y := y2_aussen - Rahmen_EckenLaenge;{ 0      1 }
    ecke[5].x := x1_aussen;
    ecke[5].y := y2_aussen - Rahmen_EckenLaenge;

    Reg := createpolygonRgn(ecke, 7,winding);
    if ptinRegion(Reg, punkt.x, punkt.y) then
    begin
      pruefe_bereich := in_lu;
      deleteobject(Reg);{&CK8d:wÅrde anderswo nicht mehr gelîscht!}
      exit;
    end;
    deleteobject(Reg);
  end{Pr¸fung lohnt}
{ELSE
  pruefe_bereich := nichts;} {&TU28: ‹berfl¸ssig, wird oben schon gesetzt}
end;{pruefe_bereich}

procedure Invert_Rectangle(DC: HDC; pos1, pos2: TPoint);
  {const lb = 2;} {&TU29: Unnˆtig, wird nirgends gebraucht}
var{recht :Trect;} {&TU29: Auch nie verwendet!}
  {NewRop,} {&TU29: Auch gespart, SPARWAHN ...}
  saverop: Integer;
begin{Invert_Rectangle}
  { NewRop := r2_not;}
  Saverop := setrop2(DC, r2_not);{&TU29: Variable NewROP durch direkten Argumenteinsatz gespart}
  moveto(DC, pos1.x, pos1.y);
  lineto(DC, pos1.x, pos2.y);
  lineto(DC, pos2.x, pos2.y);
  lineto(DC, pos2.x, pos1.y);
  lineto(DC, pos1.x, pos1.y);
  setrop2(DC, SaveRop);
end;{Invert_Rectangle}

{%PK folgende drei Funktionen neu dazugeschrieben}
function NurVarName(Var_Name: shortstring): String;
{Funktion um Array-informationen aus x-, ybez abzuschneiden.
NurVarName(ëalpha[4,6,8]í) --> ëalphaí}
var 
  p, index: Integer;
begin{NurVarName}
  Var_Name := trim(Var_Name);
  p := pos('[', Var_Name);
  if p > 0 then Delete(Var_Name, p, length(Var_Name));
  Var_Name := trim(Var_Name);
  p := pos('%', Var_Name);
  if p > 0 then Delete(Var_Name, p, length(Var_Name));
  Var_Name := trim(Var_Name);
  p := pos('=', Var_Name);
	if p > 0 then Delete(Var_Name, p, length(Var_Name));
	Var_Name := trim(Var_Name);
	NurVarName := Var_Name
end;{NurVarName}

function gross(Text: shortstring): shortstring;
var 
  i: Integer;
  temp: shortstring;{%PK f¸hre temp ein, da Funktion schon Probleme gemacht hat
											 vielleicht hilft's ja}
begin{gross}
  temp := Text;
  for i := 1 to length(temp) do temp[i] := UpCase(temp[i]);
  gross := temp;
end;{NurVarName}

function klein(Text: shortstring): shortstring;
begin
  klein := lowercase(Text);
end;{NurVarName}

function my_arctan(var x, y: Real48): Real48;
begin
  if x <> 0 then 
  begin
    if (y >= 0) and (x > 0) then my_arctan := arctan(y / x) * 180 / pi;
    if (y < 0) and (x > 0) then my_arctan := arctan(y / x) * 180 / pi + 360;
    if (x < 0) then my_arctan := arctan(y / x) * 180 / pi + 180;
  end
  else 
  begin
    if y < 0 then my_arctan := 270;
    if y = 0 then my_arctan := 0;
    if y > 0 then my_arctan := 90;
  end;
end;

function stutze_Winkel(phi: Real48): Real48;
begin
  if (phi >= 360) or (phi < 0) then
  begin
    phi := phi - int(phi / 360) * 360;{entspricht yy mod 360}
    if phi < 0 then phi := phi + 360;
  end;
  stutze_Winkel := phi;
end;

function minimum(z1, z2: Longint): Longint;{&SB1: ge‰ndert}
begin
  if z1 < z2 then minimum := z1
  else minimum := z2;
end;

function realStr(w: Real48): shortstring;{&CK11b}
var 
  S: shortstring;
begin
	Str(w: 1: 10,S);
	while (Length(s) > 12) and (S[Length(S)] <> '.') do Delete(S, length(S), 1);
	while S[Length(S)] = '0' do Delete(S, length(S), 1);
  if S[Length(S)] = '.' then Delete(S, length(S), 1);
  realStr := S;
end;

function vali(ntext: shortstring): Longint;{&SB2: neu}
var 
  tempi: Longint;
  nix: Integer;
begin
  val(ntext, tempi, nix);
  if nix = 0 then vali := tempi 
  else vali := 0;
end;

function valr(ntext: shortstring): Real48;{&SB75: neu}
var 
  tempr: Real48;
  nix: Integer;
begin
  val(ntext, tempr, nix);
  if nix = 0 then valr := tempr 
  else valr := 0;
end;

function roundup(dividend, divisor: Real48): Longint;{&SB7: neu}
begin
  if dividend * divisor > 0 then
  begin
    if teilbar(dividend, divisor) then roundup := trunc(dividend / divisor)
    else roundup := trunc(dividend / divisor) + 1;
  end
  else
  begin
    if teilbar(dividend, divisor) then roundup := trunc(dividend / divisor)
    else roundup := trunc(dividend / divisor) - 1;
  end;
end;

function teilbar(nzahl, nteiler: Real48): Boolean;{&SB7: neu}
begin
  if trunc(nzahl / nteiler) = nzahl / nteiler then teilbar := True 
  else teilbar := False;
end;

function stri(z: Longint): shortstring;{&SB7: neu}
var
  ststring: String;
begin
  str(z, ststring);
  stri := ststring;
end;

function strr(z: extended; fp: Shortint): shortstring;{&SB7: neu}
var 
  ststring: String;
begin
  if fp <> -1 then str(z: 0: fp, ststring)
  else
  begin
    str(z, ststring);
  end;
  repeat
    if ststring[1] = ' ' then ststring := copy(ststring, 2,length(ststring) - 1)
    until ststring[1] <> ' ';
  strr := ststring;
end;

function rechtecke_ueberlappen(r1, r2: trect): Boolean;{&SB1: neu}
begin
  rechtecke_ueberlappen := (((r2.left >= r1.left) and (r2.left <= r1.right)) or ((r2.right >= r1.left) and (r2.right <= r1.right))) and
    (((r2.top >= r1.top) and (r2.top <= r1.bottom)) or ((r2.bottom >= r1.top) and (r2.bottom <= r1.bottom)));
end;

function maximum(z1, z2: Longint): Longint;{&SB1: neu}
begin
  if z1 > z2 then maximum := z1
  else maximum := z2;
end;

procedure moveto(dc: hdc; x, y: Integer);
begin
  movetoex(dc, x, y, NIL);
end;

procedure setfarbe(ein: tcombobox; farbe: TcoloR);
begin
  ein.items.Clear;
  ein.items.add({$ifdef usa}'black'{$else}
    {$ifdef fra}'noir'{$else}'schwarz'{$endif}{$endif});
  ein.items.add({$ifdef usa}'white'{$else}
    {$ifdef fra}'blanc'{$else}'weiﬂ'{$endif}{$endif});
  ein.items.add({$ifdef usa}'blue'{$else}
    {$ifdef fra}'bleu'{$else}'blau'{$endif}{$endif});
  ein.items.add({$ifdef usa}'red'{$else}
    {$ifdef fra}'rouge'{$else}'rot'{$endif}{$endif});
  ein.items.add({$ifdef usa}'green'{$else}
    {$ifdef fra}'vert'{$else}'gr¸n'{$endif}{$endif});
  ein.items.add({$ifdef usa}'yellow'{$else}
    {$ifdef fra}'jaune'{$else}'gelb'{$endif}{$endif});
  ein.items.add({$ifdef usa}'turquoise'{$else}
    {$ifdef fra}'turquois'{$else}'t¸rkis'{$endif}{$endif});
  ein.items.add({$ifdef usa}'violet'{$else}
    {$ifdef fra}'violet'{$else}'violett'{$endif}{$endif});

  ein.ItemIndex := -1;
  if farbe = f_schwarz then ein.ItemIndex := 0;
  if farbe = f_weiss then ein.ItemIndex := 1;
  if farbe = f_blau then ein.ItemIndex := 2;
  if farbe = f_rot then ein.ItemIndex := 3;
  if farbe = f_gruen then ein.ItemIndex := 4;
  if farbe = f_gelb then ein.ItemIndex := 5;
  if farbe = f_tuerkis then ein.ItemIndex := 6;
  if farbe = f_violett then ein.ItemIndex := 7;
end;

procedure setfarbe_andere(ein: tcombobox; farbe: TcoloR);
begin
  setfarbe(ein, farbe);
  ein.items.add('andere');
  if farbe = f_schwarz then ein.ItemIndex := 0;
  if farbe = f_weiss then ein.ItemIndex := 1;
  if farbe = f_blau then ein.ItemIndex := 2;
  if farbe = f_rot then ein.ItemIndex := 3;
  if farbe = f_gruen then ein.ItemIndex := 4;
  if farbe = f_gelb then ein.ItemIndex := 5;
  if farbe = f_tuerkis then ein.ItemIndex := 6;
  if farbe = f_violett then ein.ItemIndex := 7;
  if ein.ItemIndex = -1 then ein.ItemIndex := 8;
end;

function getfarbe(ItemIndex: Integer): TcoloR;
var 
  farbe: Longint;
begin
  farbe := f_schwarz;
  case ItemIndex of
    0: farbe := f_schwarz;
    1: farbe := f_weiss;
    2: farbe := f_blau;
    3: farbe := f_rot;
    4: farbe := f_gruen;
    5: farbe := f_gelb;
    6: farbe := f_tuerkis;
    7: farbe := f_violett;
  end;
  getfarbe := farbe;
end;

function getfarbnr(nfarbe: TcoloR): Byte;
var 
  farbe: Longint;
begin
  farbe := 8;
  if nfarbe = f_schwarz then farbe := 0;
  if nfarbe = f_weiss then farbe := 1;
  if nfarbe = f_blau then farbe := 2;
  if nfarbe = f_rot then farbe := 3;
  if nfarbe = f_gruen then farbe := 4;
  if nfarbe = f_gelb then farbe := 5;
  if nfarbe = f_tuerkis then farbe := 6;
  if nfarbe = f_violett then farbe := 7;
  getfarbnr := farbe;
end;

function getfarbnrstring(nfarbe: String): Byte;
begin
  if nfarbe = 'f_schwarz' then getfarbnrstring := 0;
  if nfarbe = 'f_weiss' then getfarbnrstring := 1;
  if nfarbe = 'f_blau' then getfarbnrstring := 2;
  if nfarbe = 'f_rot' then getfarbnrstring := 3;
  if nfarbe = 'f_gruen' then getfarbnrstring := 4;
  if nfarbe = 'f_gelb' then getfarbnrstring := 5;
  if nfarbe = 'f_tuerkis' then getfarbnrstring := 6;
  if nfarbe = 'f_violett' then getfarbnrstring := 7;
end;

constructor tcollectionx.init;
var 
  pz: Integer;
begin
  new(items);
  for pz := 0 to cmaxitemlistitems - 1 do items^[pz] := NIL;
  Count := 0;
end;

destructor tcollectionx.done;
var 
  pz: Integer;
begin
//  for pz := 0 to Count - 1 do Free(items^[pz]);
	FreeAll;
  Count := 0;
  dispose(items);
end;

procedure tcollectionx.insert(item: pointer);
begin
  items^[Count] := item;
  inc(Count);
end;

procedure tcollectionx.atdelete(index: Integer);
var 
  pz: Integer;
begin
  for pz := index to Count - 2 do items^[pz] := items^[pz + 1];
  items^[Count - 1] := NIL;
  dec(Count);
end;

procedure tcollectionx.atinsert(index: Integer; item: pointer);
var 
  pz: Integer;
begin
  for pz := Count - 1 downto index do items^[pz + 1] := items^[pz];
  items^[index] := item;
  inc(Count);
end;

function tcollectionx.at(index: Integer): pointer;
begin
  if Count = 0 then at := NIL
  else
  begin
    if index < 0 then at := items^[0]
    else if index >= Count then at := items^[Count - 1]
    else at := items^[index];
  end;
end;

function tcollectionx.indexof(item: pointer): Integer;
var 
  pz: Integer;
begin
  pz := -1;
  repeat
    inc(pz);
  until (pz = Count) or (item = items^[pz]);
  if pz = Count then indexof := -1 
  else indexof := pz;
end;

procedure tcollectionx.freeitem(item: pointer);
begin
  if Item <> NIL then Dispose(pobjectx(Item), Done);
  item := NIL;
end;

procedure tcollectionx.Delete(item: pointer);
var 
  tempitem: Integer;
begin
  tempitem := indexof(item);
  if tempitem <> -1 then atdelete(tempitem);
end;

procedure tcollectionx.Free(item: pointer);
begin
  Delete(item);
  freeitem(item);
end;

procedure tcollectionx.freeall;
var 
  pz: Integer;
begin
  for pz := 0 to Count - 1 do if items[pz] <> NIL then dispose(pobjectx(items[pz]), done);
  Count := 0;
end;

destructor tobjectx.done;
begin
  {DONE}
end;

function isnewitem(ein: tcombobox; item: shortstring): Boolean;
var 
  pz: Longint;
begin
  isnewitem := True;
  for pz := 0 to ein.items.Count - 1 do if gross(trim(ein.items.strings[pz])) = gross(trim(item)) then isnewitem := False;
  if item = '' then isnewitem := False;
end;

function getitemnr(ein: tcombobox; item: shortstring): Longint;
var 
  pz: Longint;
begin
	getitemnr := 0;
	if item = '' then exit;
  for pz := 0 to ein.items.Count - 1 do if gross(trim(ein.items.strings[pz])) = gross(trim(item)) then getitemnr := pz;
end;

procedure selectitem(ein: tcombobox; item: shortstring);
begin
  ein.ItemIndex := getitemnr(ein, getonlyvarname(item));
end;

function getonlyvarname(Name: shortstring): shortstring;
var
	position, position2: Byte;
begin
	position := pos('[', Name);
	position2 := pos('=', Name);
	if (position > 1) and ((position2 = 0) or (position < position2)) then getonlyvarname := trim(copy(Name, 1,position - 1))
	else if (position = 0) and (position2 > 1) then getonlyvarname := trim(copy(Name, 1, position2 - 1))
	else getonlyvarname := trim(Name);
end;

function getonlyvararray(Name: shortstring): shortstring;
var
	position: Byte;
begin
	position := pos('=', Name);
	if position > 1 then getonlyvararray := trim(copy(Name, 1, position - 1))
	else getonlyvararray := trim(Name);
end;

function getonlyarraynumber(Name: shortstring): Longint;
var 
  position: Byte;
begin
  position := pos('[', Name);
  if position > 1 then getonlyarraynumber := vali(trim(copy(Name, position + 1,pos(']', Name) - position - 1)))
  else getonlyarraynumber := 0;
end;

function s2l(punkt: tpoints): tpoint;
begin
	s2l.x := punkt.x;
	s2l.y := punkt.y;
end;

function l2s(punkt: tpoint): tpoints;
begin
	l2s.x := Maximum(-32768, Minimum(32767, punkt.x));
	l2s.y := Maximum(-32768, Minimum(32767, punkt.y));
end;

function wertx(teiler, Text: shortstring; x: Byte): shortstring;
var
	pz: Byte;
	tpos: Integer;
begin
	for pz := 2 to x do
  begin
    tpos := pos(teiler, Text) + length(teiler);
    Text := copy(Text, tpos, length(Text) - tpos + 1);
  end;
  tpos := pos(teiler, Text) - 1;
  if tpos = -1 then tpos := length(Text);
  wertx := copy(Text, 1,tpos);
end;

function get16bithandle(nhandle: Longint): Word;
begin
  get16bithandle := loword(nhandle);
end;

procedure zeichne_bitmap_transparent(dc: hdc; left, top: Integer; bitmap: tbitmap; transparent_farbe: TcoloR);
var 
  px, py: Integer;
begin
  for px := 0 to bitmap.Width - 1 do for py := 0 to bitmap.Height - 1 do if bitmap.canvas.pixels[px, py] <> transparent_farbe then setpixel(dc, left + px, top + py, bitmap.canvas.pixels[px, py]);
end;

procedure zeichne_farbe_glyph(knopf: tspeedbutton; farbe: TcoloR);
var 
  tempbitmap: tbitmap;
begin
  tempbitmap := tbitmap.Create;
  tempbitmap.Width := knopf.Width - 4;
  tempbitmap.Height := knopf.Height - 4;
  tempbitmap.canvas.brush.style := bssolid;
  tempbitmap.canvas.pen.style := pssolid;
  if farbe = clwhite then
  begin
    tempbitmap.canvas.brush.color := f_keine;
    tempbitmap.canvas.pen.color := f_keine;
  end
  else
  begin
    tempbitmap.canvas.brush.color := farbe;
    tempbitmap.canvas.pen.color := farbe;
  end;
  tempbitmap.canvas.rectangle(2,2,tempbitmap.Width - 2,tempbitmap.Height - 2);
  knopf.glyph := tempbitmap;
  knopf.numglyphs := 1;
  tempbitmap.Free;
end;

function zeichne_outlinedtext_pt(DC: HDC; position: Tpoint; Text: PChar; l_farbe, outline_farbe: TcoloR;
  hoehe: Integer; flags: Word; dick: Boolean): Longint;
begin
  zeichne_text_pt(DC, point(position.x - 1,position.y), Text, outline_farbe, hoehe, flags, dick);
  zeichne_text_pt(DC, point(position.x + 1,position.y), Text, outline_farbe, hoehe, flags, dick);
  zeichne_text_pt(DC, point(position.x, position.y - 1), Text, outline_farbe, hoehe, flags, dick);
  zeichne_text_pt(DC, point(position.x, position.y + 1), Text, outline_farbe, hoehe, flags, dick);
  zeichne_outlinedtext_pt := zeichne_text_pt(DC, point(position.x, position.y), Text, l_farbe, hoehe, flags, dick);
end;

function getElementTypNameFromElement(element: pointer): String;
begin
  if pelement(element).typ = ed_schieber then
  begin
    case pschieber(element).eigen.Schiebertyp of
      id_schieber: getElementTypNameFromElement := 'Scrollbar';
      id_schalter: getElementTypNameFromElement := 'Switch';
      id_taster: getElementTypNameFromElement := 'Push button';
    end;
  end
  else getElementTypNameFromElement := getelementtypname(pelement(element).typ)
end;

function getElementTypName(typ: ted_werkzeug): String;
begin
	case typ of
		ed_zlinie: getElementTypName := {$ifdef usa} 'Line' {$else} 'Linie' {$endif};
		ed_zrechteck: getElementTypName := {$ifdef usa} 'Rectangle' {$else}'Rechteck'{$endif};
		ed_dreieck: getElementTypName := {$ifdef usa} 'Triangle' {$else}'Dreieck'{$endif};
		ed_video: getElementTypName := 'Video';
		ed_vektor: getElementTypName := {$ifdef usa} 'Vector' {$else}'Vektor'{$endif};
		ed_feder: getElementTypName := {$ifdef usa} 'Spring' {$else}'Feder'{$endif};
		ed_widerstandkette: getElementTypName := {$ifdef usa} 'Rectangle chain' {$else}'Rechteckkette'{$endif};
		ed_bitmap: getElementTypName := 'Bitmap';
		ed_kreis: getElementTypName := {$ifdef usa} 'Circle' {$else}'Kreis'{$endif};
		ed_pfeil: getElementTypName := {$ifdef usa} 'Wide arrow' {$else}'Breitpfeil'{$endif};
		ed_pfeilNeu: getElementTypName := {$ifdef usa} 'Wide arrow' {$else}'Breitpfeil'{$endif};
		ed_uhr: getElementTypName := {$ifdef usa} 'Clock' {$else}'Uhr'{$endif};
		ed_text: getElementTypName := 'Text';
		ed_skala: getElementTypName := {$ifdef usa} 'Scale' {$else}'Skala'{$endif};
		ed_vektor_reihe: getElementTypName := {$ifdef usa} 'Vector chain' {$else}'Reihenvektor'{$endif};
		ed_benutzer_bitmap: getElementTypName := {$ifdef usa} 'User''s bitmap' {$else}'Ben. Bitmap'{$endif};
		ed_grossanzeige: getElementTypName := {$ifdef usa} 'Digital display' {$else}'Groﬂanzeige'{$endif};
		ed_schieber: getElementTypName := {$ifdef usa} 'Scrollbar' {$else}'Schieber'{$endif};
		ed_graph: getElementTypName := {$ifdef usa} 'Graph' {$else}'Graphenfenster'{$endif};
		ed_zeigerinstrument: getElementTypName := {$ifdef usa} 'Analog display' {$else}'Zeiger'{$endif};
		ed_balken: getElementTypName := {$ifdef usa} 'Bar display' {$else}'Balken'{$endif};
	end;
end;

function getverbindungsTypName(typ: tverb_typ): String;
begin
  case typ of
    fixiert: getverbindungstypname := {$ifdef usa}'fixed' {$else}'fixiert'{$endif};
    absolut: getverbindungstypname := {$ifdef usa}'absolute' {$else}'absolut'{$endif};
    relativ: getverbindungstypname := {$ifdef usa} 'relative' {$else}'relativ'{$endif};
    referenz: getverbindungstypname := {$ifdef usa}'following' {$else}'Nachl‰ufer'{$endif};
    mitbewegen: getverbindungstypname := {$ifdef usa}'const. form' {$else}'konst. Form'{$endif};
  end;
end;

function getxbezfromgraph(graph: String): String;
var 
  pfeilpos: Byte;
begin
  pfeilpos := pos(' -> ', graph);
  if pfeilpos = 0 then getxbezfromgraph := ''
  else getxbezfromgraph := copy(graph, 1,pfeilpos - 1);
end;

function getybezfromgraph(graph: String): String;
var 
  pfeilpos: Byte;
begin
  pfeilpos := pos(' -> ', graph);
  if pfeilpos = 0 then getybezfromgraph := ''
  else getybezfromgraph := copy(graph, pfeilpos + 4,length(graph) - pfeilpos - 3);
end;

function booleantostring(wert: Boolean): String;
begin
  if wert then booleantostring := '1'
  else booleantostring := '0';
end;

function stringtoboolean(wert: String): Boolean;
begin
  if wert = '1' then stringtoboolean := True 
  else stringtoboolean := False;
end;

function get4bitcolor(color: Integer): tcolor;
begin
  case color of
    1: get4bitcolor := clBlack;
    2: get4bitcolor := clmaroon;
    3: get4bitcolor := clgreen;
    4: get4bitcolor := clolive;
    5: get4bitcolor := clnavy;
    6: get4bitcolor := clpurple;
    7: get4bitcolor := clteal;
    8: get4bitcolor := clsilver;
    9: get4bitcolor := clgray;
    10: get4bitcolor := clred;
    11: get4bitcolor := cllime;
    12: get4bitcolor := clyellow;
    13: get4bitcolor := clblue;
    14: get4bitcolor := clfuchsia;
    15: get4bitcolor := claqua;
    16: get4bitcolor := clwhite;
    else get4bitcolor := -1;
  end;
end;

function addZero(text: String): String;
var Zaehler: Integer;
begin
	for Zaehler := 1 to length(text) do if text[zaehler] = ',' then text[zaehler] := '.';
	if copy(trim(text), 1, 1) = '.' then text := '0' + trim(text);
	if copy(trim(text), 1, 2) = '-.' then text := '-0' + copy(trim(text), 2, length(trim(text)) - 1);
	addZero := text;
end;

function signum(x: extended): integer;
begin
	if x > 0 then signum := 1
	else if x < 0 then signum := -1
		else signum :=0;
end;

end.
