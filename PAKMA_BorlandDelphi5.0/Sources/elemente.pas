{************************************************
 *             P A K M A  f¸r Windows           *
 *                                              *
 *               Unit ELEMENTE                  *
 ************************************************

 Diese Unit stellt Animationselemente zur Verf¸gung

{&CK17ab: Nach Klick auf einen Schieber wird das Kernprogramm wieder in den
        Vordergrund gebracht}
{&SB1: Zwischengespeicherte Bildschirmausgaben und transparenter Text}
{&SB2: Schriftart und -grˆﬂe ver‰nderbar}
{&SB10: Schieberposition beim Laden Beibehalten}
{&SB11: Transparente Bitmaps}
{&SB12: Gespiegelte Bitmaps}
{&SB19: Benutzerdefiniertes Bitmap}
{&SB29: belegten Arbeitsspeicher wieder freigeben}
{&SB42: Pakma st¸rzt beim Laden von Projekten nicht mehr ab}
{&SB59: Feldgrˆﬂe bei Groﬂanzeige nun frei definierbar}
{&SB64: bei Groﬂanzeigen wird nun w‰hrend des Projektstarts nur '0' ausgegeben}
{&SB65: bei Groﬂanzeigen wird nun w‰hrend des Projektstarts nur '0' ausgegeben - Verbesserung}

{énderungen bis 7.7.97}

{&CK16 : Ressourcedatei ELEMENTE.RES wird nicht mehr verwendet. Diese
			 Ressourcen sind jetzt nach PAKMA.RES verlagert, die durch PAKMAIN
			 ohnehin zur VerfÅgung steht.


SCHIEBER: FÅr die Implementation werden 4 neue Objekte benîtigt:
				TSCHIEBER ist ein Nachkomme von TELEMENT mit den entsprechenden
				Implementationen der virtuellen Methoden von TELEMENT; die Eigen-
				schaften des Schiebers werden im Record MSUTILS.PSCHIEBEREIGENREC
				zusammengefa·t.
        TSCROLLVAR, ein Nachkomme von TSCROLLBAR, ist der eigentliche, auf
        dem Bildschirm angezeigte und auf Mausaktionen reagierende Schieber.
				Er ist ein selbstÑndiges Windows-Steuerelement, jedoch erweitert um
        die nîtige Schnittstelle zum zugehîrigen TSCHIEBER. Die Text- und
				Zahlenanzeige sowie der Rahmen um den Schieber werden von TSCHIEBER
				realisiert.
				Schlie·lich gehîren der Eigenschaftsdialog TSCHIEBER_DIAG sowie
				der Stream-Record RSCHIEBER dazu.

{&CK10a-b : neues Steuerelement TSCROLLVAR: Nachkomme von TSCROLLBAR. (s.o.)
			 Das zusÑtzliches Feld FPARENT speichert das Animationselement TSCHIEBER,
			 zu dem der Schieber gehîrt.
       Die Init-Prozedur ist erweitert, um FPARENT zu definieren.
			 Die SetupWindow-Prozedur ist erweitert, um bei der Initalisierung
			 bereits die Skalierung und die Position des Schiebers einzustellen.
			 Die Erweiterung der Prozedur DEFWNDPROC dient dazu, eine énderung
			 des Schieberwerts zu erkennen und in diesem Fall ein Neuzeichnen
			 des Zahlenwerts zu veranlassen; dies geschieht indirekt durch eine
			 Ausgabefenster-PAINT-Anforderung (ungÅltig-machen des Fensterbereichs),
			 die wiederum TSCHIEBER.ZEICHNEN aufruft.
			 Achtung: die Botschaft, die Windows beim Bewegen des Schiebers erzeugt,
			 sind fÅr Windows3.xx und Windows 95 nicht identisch! Die Methode
			 ÅberprÅft beide mîgliche Botschaften.}

{&CK11a-c: Objekt TSCHIEBER, das das 'Drumherum' um den Schieber realisiert.
			 Die Hauptarbeit steckt in der Methode ZEICHNEN; sie mu· neben dem
			 Zeichnen ggf. auch die Grî·e und Ausrichtung des Schiebers sowie die
       Textgrî·e in AbhÑngigkeit des aufgezogenen Rahmens korrigieren oder
			 die Rahmengrî·e bei grî·erem Platzbedarf fÅr die Textierung anpassen.
       Das ganze funktioniert so, da· (bei horizontalem Schieber) zunÑchst
       die Textgrî·e proportional zur Rahmenhîhe festgelegt wird, womit auch
       die Schieberhîhe feststeht. Hieraus kann der horizontale Platzbedarf
			 fÅr die Beschriftung berechnet werden; die Rahmenbreite wird dann,
			 falls nîtig geÑndert, ohne die eigentliche Schieberbreite zu Ñndern;
       diese kann sich aber vorher durch das Aufziehen des Rahmens durchaus
			 geÑndert haben. FÅr den Benutzer hei·t das, da· beim Aufziehen des
			 Rahmens der Schieber um die gleiche Breite verÑndert wird wie der
       Rahmen; anschlie·end wird der Rahmen aber wieder an die Textbreite
			 angepa·t.
       Die Methode ZEICHNE_TEXT ist derjenige Teil von ZEICHNEN, der den
       aktuellen Schieberwert anzeigt; er wird beim Bewegen des Schiebers
       aufgerufen, wenn sonst nichts neu gezeichnet werden braucht.

{&CK12a-b: Objekt TSCHIEBER_DIAG stellt den Eigenschaftsdialog fÅr
			 Schieber, Schalter und Taster dar und fÅllt die Felder entsprechend.
			 Trotz unterschiedlicher Dialogressourcen ist die Bearbeitung so Ñhnlich,
			 da· auf separate Definition von Methoden verzichtet wurde.
{&CK13: Stream-Objekt RSchieber

{&CK14a-b: LoadTGEdit speichert den Zugriff auf das Ausgabefenster, in dem
				sich der Schieber befindet; mu· als globale Variable definiert
				werden, da ELEMENTE keinen Zugriff auf das in PAKMAIN eingerichtete
				Ausgabefenster hat und die Zuweisung in PAKMAIN geschieht. Der
				Åbliche Weg, das aufrufende Fenster der Init-Prozedur zu Åbergeben,
				wÅrde zu viele énderungen an anderer Stelle erfordern.
{&CK15a-d: Der Zeiger PAINT_AKT_SCHIEBER wird verwendet, um nach dem
				Bewegen eines Schiebers den neuen Zahlenwert anzuzeigen. Da der
        TSCHIEBER keinen eigenen Zeichenkontext hat, ist das Zeichnen des
				Zahlenwerts nur Åber einen PAINT-Aufruf des Ausgabefensters mîglich;
				dessen vollstÑndiges Neuzeichnen dauert aber viel zu lange.
        PAINT_AKT_SCHIEBER wird nun verwendet, um die PAINT-Methode anzuweisen,
				nur den Schieberwert, auf den PAINT_AKT_SCHIEBER zeigt, neu zu
				zeichnen; ist der Zeiger NIL, wird PAINT 'normal' ausgefÅhrt.
{énderungen bis 3/97}

{&CK9a-h: Korrekturen bewirken, da· eine ausgewÑhlte Bitmap sofort gezeichnet
        wird und nicht erst nach dem nÑchsten Klick irgendwo im Ausgabefenster.
				Dazu war es nîtig, die Grî·e der Bitmap in den Eigenschaften-Dialog
        zu kopieren, da dieser auf die ursprÅngliche Bitmap keinen Zugriff hat.

{&CK8:  In der Prozedur TBildauswahl.wmlbuttondown wird die Botschaft
				wm_drawitem nicht mehr gesendet, da die Botschaftsparameter ohnehin
				falsch waren und mit Windows 95 zu undefinierten Zeigern fÅhren. Das
        Neuzeichnen der ausgewÑhlten Bitmap funktioniert so nicht, aber anders.

{&CK7:  Feldgrenzen fÅr TVarliste.min/max waren zu niedrig; fÅhrt zur
				Zerstîrung anderer (!) Objekte, wenn 20 Variablen verwendet werden}

{&CK6:  StringlÑnge begrenzt, da Feld fÅr Variableneingabe ohnehin auf 20
				Zeichen begrenzt ist. Spart 5KB im Datensegment.}

{&CK4:  verhindert, da· bei jeder Aktualisierung einer Gro·anzeige der
				alte Zeichenstift zur Speicherleiche wird.}
{&CK5:  Korrektes Entfernen einer Gro·anzeige beim Beenden}

{&CK3:  Variablenliste wird jetzt aus VarlistFeld^ statt Feld^ ausgelesen}

{&ms0:  Fehlerhafte Skalierung der Uhr}
{&ms1:  Empfindlichkeit der Breitpfeil-Skalierung erhˆht}
{&ms2:  Neue Prozedur zeichne_marken f¸r Text: nur noch Startmarke wird
				gezeichnet}
{&ms3:  entsprechend f¸r TBitmap}

{&CK1:  Initialisierung von 'st.ybez' ergÑnzt}
{&CK2:  Beim Laden wird fehlende Initialisierung (soweit erkennbar) ergÑnzt}

unit ELEMENTE;

{&CK16 : Verweis auf Ressourcendatei ELEMENTE.RES nicht mehr erforderlich}

interface

uses Math, Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs, Menus, pakobj, pakconst, pakglob,
  msutils, stdctrls, fdebug, dcavi;

{uses wintypes,winprocs,,commdlg,sysutils,classes,forms,stdctrls,messages,graphics;}

{ƒnderung 18.1.94 MS :
 PROCEDURE TPFEIL.EIGENSCHAFTEN :
 Faktor f¸r Breitpfeil wird jetzt korrekt zugewiesen. 'Erg‰nzung'suchen !}


const
	mh = 3;
  id_km_Stempeln = 776;{%PK:}
  id_km_eigenschaften = 777;
  id_km_NachVorne = 778;
	id_km_NachHinten = 779;
	id_km_maximize = 780;
  id_km_loeschen = 790;
	idhelp = 998;
	max_breite = 30;

  konstant = {$ifdef usa}'[ constant ]=1'
    {$else}{$ifdef fra}'[ constante ]=1'
    {$else}'[ konstant ]=1'{$endif}{$endif};
  konst = {$ifdef usa}'[ constant ]'
    {$else}{$ifdef fra}'[ constante ]'
		{$else}'[ konstant ]'{$endif}{$endif};
  konstant2 = '[ konstant ]=1';
  konst2 = '[ konstant ]';
	cversatz = '[ Versatz ]';
  cfest = '[ konstant ]';

	textbreite_div = 65536;

type
	{&4}

  tnullpunkt_markierte = (markierte, alle, nur_s, nur_e);

{    PIndexArray=^TIndexArray;
		 TIndexArray=Array [1..10] of integer;
		 Preal=^real48;                             }

	{%PK neuer TVerb_punkt reihe_endp f¸r Reihenelement}
	TVerb_punkt = (startp, endp, reihe_endp);

  TOperation = (ver, hor, all, aro, alu);

  {%PK21 wurde ans jetzt alte Pakma angepaﬂt}
  TPos_structAlt = record
		typ: TVerb_typ;
		xbez,
    ybez: String[entry];
    null: Tpoints;
		null_noch_setzen: Boolean;
    f_xb,
		f_yb,
    f_x,
    f_y: Real48;
    zeiger_x,
		zeiger_y: Smallint;
    zeiger_ref: ppoint;
		ref_index: Smallint;
    ref_punkt: TVerb_punkt;
    ref_dx,
    ref_dy: Smallint;
		{Um Skalierung mit Bereichsgrenzen / Graph zu verbinden:}
{Wenn dieser Bereich aktiv ist, kˆnnen alte Daten nicht mehr
								geladen werden !}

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


	PPos_Struct = ^TPos_Struct;
	TPos_struct = record
		typ: TVerb_typ;
		xbez,
		ybez: String[entry];
		{%PK4:neu Anfang um Zugriff auf Arrayvariablen f¸r normale Elelmente zu ermˆglichen}
		Index_x, {Index des linearisierten evtl. mehrdimensionalen Feldes}
		Index_y: Smallint;
		zeiger_auf_x, {Pointer auf ‹bergabewert aus Ausgabebefehl}
		zeiger_auf_y: Pointer;
		{%PK4:neu Ende}
		null: Tpoints;
		null_noch_setzen: Boolean;
		f_xb,
		f_yb,
		f_x,
		f_y: Real48;
		zeiger_x, {Nummer der zugehˆrigen Variable}
		zeiger_y: Smallint;
		zeiger_ref: ppoint;
		ref_index: Smallint;
		ref_punkt: TVerb_punkt;
		ref_pol: Boolean;{%PK6}
		ref_dx,
		ref_dy: Smallint;
		{Um Skalierung mit Bereichsgrenzen / Graph zu verbinden:}
{Wenn dieser Bereich aktiv ist, kˆnnen alte Daten nicht mehr
								geladen werden !}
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

	pvar_liste = ^tvar_liste;{&SB126: neu}

	TVar_liste = record
		Name: array[0..Variable_MaxAnzahl + 1] of String[20];{Liste aller Namen} {&CK6:string[20] ist besser}
		wert: TVariable;{Liste der ¸bergebenen Grˆﬂen}
		min,
		max: array[0..Variable_MaxAnzahl] of Real48;{Liste der Minima/Maxima} {&CK7:frÅher ...-1]...}
	end;

	TVarBezug = record
		Name: String[entry];
		nummer: Smallint;
		zeiger_auf_wert: pointer;
	end;

	PPosition = ^TPosition;
	TPosition = object(tobjectx)
		st: TPos_struct;
		PhiNull: SmallInt;
		AltRefName: String;
		AltXFensterName: String;
		AltYFensterName: String;
		constructor init;
		destructor done; virtual;
		procedure Zeigerinit;
		procedure bild_k(var punkt: Tpoint);
		procedure bild_uhr(radi: Integer; var punkt2: Tpoint);
	end;


  PElement = ^Telement;
  TElement = object(tobjectx)
    FParent: TForm;
		liniendicke, linienmuster: Byte;{&SB102: neu}
		startpos,
    neustartpos, {&SB1: neu}
		endpos,
    neuendpos, {&SB1: neu}
		startp_alt,
    endp_alt,
		puffer_start,
    puffer_end: Tpoint;
		s_s,
    e_s: Pposition;
		stempeln, {%PK}
		polar, {PK6}
    s_markiert,
		e_markiert,
    markiert: Boolean;
		l_farbe,
		f_farbe, l_farbe_alt, f_farbe_alt: TcoloR;
		l_breite: Smallint;
		radius: Integer;
		Typ: TEd_werkzeug;
		s_nullpunkt, e_nullpunkt: record
			markiert: Boolean;
		end;
		Name: String;
		in_hintergrund_zeichnen, berechnend, sichtbar: Boolean;
		Ebene: Integer;
		AltIndex: Integer;
		AltName: String;

		constructor INIT(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);
		destructor Done; virtual;
		procedure Zeichnen(DC: HDC); virtual;
		procedure Loeschen(DC: HDC); virtual;
		procedure Loeschen_alt(DC: HDC); virtual;
		procedure zeichne_animation(DC: HDC); virtual;
		procedure Anzahl_bestimmen; virtual;
		procedure Anzahl_bestimmen2; virtual;
		procedure berechne_absolut; virtual;
		procedure berechne_referenziert; virtual;
		procedure berechne_mitlaufen; virtual;
		procedure selbstbezug_berechnen;

		{PK4:}
    procedure mitbeweg; virtual;{wird von TGEdit aus Pakout aufgerufen}

		procedure fit_ganze_reihe; virtual;
		procedure fit_Elt_Item; virtual;
		procedure einfuegen_fit; virtual;
		procedure ziehen_fit; virtual;
		procedure get_pos; virtual;
		procedure zeichnen_v(DC: HDC); virtual;
		procedure loeschen_v(DC: HDC); virtual;
		procedure Zeichne_marken(DC: HDC); virtual;
		{%PK neue Procedure}
		procedure Markiert_false; virtual;
		function ist_Markiert: Boolean; virtual;
		procedure Loesche_marken(DC: HDC); virtual;
		function Punkt_innerhalb(DC: HDC; Punkt: Tpoint): Byte; virtual;
		function Liegt_innerhalb(DC: HDC; Bereich: TRect): Boolean; virtual;
		function In_marke(Punkt: TPoint; var marke: PPoint; var op: TOperation;
			var Versatz: PPoint): Boolean; virtual;
		procedure Verschiebe(DC: HDC; dx, dy: Integer; var posi_1, posi_2: TPoint); virtual;
		procedure Verschiebe_cursor(DC: HDC; dx, dy: Integer; var posi_1, posi_2: TPoint; Shift: Boolean); virtual;
		procedure beleg_bereich(var bereich: Trect); virtual;
		function Eigenschaften(Ap: TForm): Boolean; virtual;
		procedure AusgabeInit; virtual;
		procedure ResetPosition; virtual;
		procedure ResetLoaded; virtual;
		function GetPopupMenu: HMenu; virtual;
		procedure Zeigerinit; virtual;{%PK2: neu um Zeigerinit auf
						 Reihenelemente vererben zu kˆnnen, objektorientierter Stil}

{%PK Die folgenden Routinen sind aus Pakout ausgelagert, um eine
						 objektorientierten Stil zu erreichen und somit ƒnderungen an geerbrten
						 Objekten von TElement zu ermˆglichen, insbesondere TElementReihe und
						 dessen Nachfolger}
		procedure Element_Kopieren(var Elem: PElement); virtual;
		procedure Pruefe_Aenderung(ausschneid_index, anz: Integer); virtual;
		procedure Pruefe_Aenderung_nh(ausschneid_index, anz: Integer); virtual;
		procedure verschiebe_in_liste(anzahl: Integer); virtual;
		procedure Element_kopie_1(ausschneid: Integer; var save_index_s, save_index_e, save_index_es: Integer); virtual;
		procedure Element_kopie_2(var save_index_s, save_index_e, save_index_es: Integer); virtual;
		procedure Element_kopie_3(ausschneid: Integer; var save_index_s, save_index_e, save_index_es: Integer); virtual;
		procedure verschiebe_in_liste_2; virtual;
		procedure verbindung_fixiert; virtual;
		procedure setze_fixiert; virtual;
		procedure verbindung_relativ_set(inhalt: PEigenschaften); virtual;
		procedure verbindung_relativ_get(inhalt: PEigenschaften); virtual;
		procedure verbindung_absolut_set(inhalt: PEigenschaften); virtual;
		procedure verbindung_absolut_get(inhalt: PEigenschaften; var ppos: PPosition); virtual;
		procedure Verbindung_mitbewegen; virtual;
		procedure verbindung_referenz(bezug_index: Integer; bezug_punkt: TVerb_punkt); virtual;
		procedure verbindung_bezug(var bezug_punkt: TVerb_punkt); virtual;
		procedure Nullpunkt_ist_gewaehlt(position_1, position_2: TPoint); virtual;
		procedure setze_relativen_nullpunkt(bezug_index: Integer; bezug_punkt: TVerb_punkt); virtual;
		procedure Pruefe_Aenderung_2(ausschneid_index: Integer); virtual;
		procedure Zeichne_Verbindung(DC: HDC; liste: pcollectionx); virtual;
		procedure zeichne_nullpunkt(dc: hdc; welche_zeichnen: tnullpunkt_markierte); virtual;
		procedure zeichne_nachlaeufer(dc: hdc); virtual;
		procedure zeichne_elementname(dc: hdc); virtual;
		procedure get_bezugpos(var bezugpos: TPoint; ref_punkt: TVerb_punkt); virtual;
		procedure setze_referenz(liste: pcollectionx); virtual;
		procedure setze_referenz_2(ref_p: TVerb_punkt; var vpos: PPoint); virtual;
		procedure Skalierung_pos(Fall: Byte; var Skal_pos: PPosition); virtual;
		procedure verschiebe_rel_nullpunkt; virtual;
		procedure verschiebe_abs_versatz; virtual;
		procedure set_puffer;
		procedure Skalierung_festlegen;
		procedure PolarSkalierung_festlegen;
		procedure AktualisiereSkalen(Liste: PCollectionX);
	end;

	PZLinie = ^TZlinie;
	TZLinie = object(TElement)
		constructor init(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);
		procedure Zeichnen(DC: HDC); virtual;
		procedure Zeichne_Animation(DC: HDC); virtual;
		procedure Loeschen(DC: HDC); virtual;
		function Punkt_innerhalb(DC: HDC; Punkt: Tpoint): Byte; virtual;
    procedure Element_Kopieren(var P: PElement); virtual;
	end;

	PZRechteck = ^TZRechteck;
	TZRechteck = object(TElement)
		constructor init(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);
		procedure Zeichnen(DC: HDC); virtual;
		procedure Loeschen(DC: HDC); virtual;
		procedure Element_Kopieren(var P: PElement); virtual;
	end;

	PPfeilNeu = ^TPfeilNeu;
	TPfeilNeu = object(TElement)
		breite: TVarbezug;
		breite_f: Real48;
		Laenge: Real48;
		dreh_mitte: Boolean;
		lauf_faktor: Real48;
		alter_wert: Real48;
		Editierbreite: Integer;
		FesteLaenge: Boolean;
		constructor init(Position1, Position2: TPoint; LFarb, FFarb: TcoloR; Markiert_: Boolean; nparent: TForm);
		procedure Zeichnen(DC: HDC); virtual;
		procedure Zeichne_animation(DC: HDC); virtual;
		procedure Loeschen(DC: HDC); virtual;
		function Punkt_Innerhalb(DC: HDC; Punkt: TPoint): Byte; virtual;
		procedure beleg_bereich(var bereich: Trect); virtual;
		procedure AusgabeInit; virtual;
		procedure Zeigerinit; virtual;
		procedure Element_Kopieren(var P: PElement); virtual;
		procedure resetposition; virtual;
		procedure resetLoaded; virtual;
	end;

	PPfeil = ^TPfeil;
	TPfeil = object(TElement)
		breite: TVarbezug;
		breite_f: Real48;
		Laenge: Real48;
		dreh_mitte: Boolean;
		lauf_faktor: Real48;
		alter_wert: Real48;
		Editierbreite: Integer;
		constructor init(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);
		procedure Zeichnen(DC: HDC); virtual;
		procedure Zeichne_animation(DC: HDC); virtual;
		procedure Loeschen(DC: HDC); virtual;
		procedure berechne_absolut; virtual;
		procedure berechne_referenziert; virtual;
		procedure berechne_mitlaufen; virtual;
		function Punkt_innerhalb(DC: HDC; Punkt: Tpoint): Byte; virtual;
		procedure beleg_bereich(var bereich: Trect); virtual;
		procedure AusgabeInit; virtual;
		procedure Zeigerinit; virtual;
		procedure Element_Kopieren(var P: PElement); virtual;
		procedure resetposition; virtual;
		procedure resetLoaded; virtual;
	end;

{PVektor = ^TVektor;
TVektor = Object(TElement)
						constructor init(Position1,Position2 : Tpoint;lfarb,ffarb : TcoloR;markiert_:boolean);
						Procedure Zeichnen(DC :HDC); virtual;
						Procedure Loeschen(DC :HDC); virtual;

						 PROCEDURE berechne_absolut; virtual;
						 PROCEDURE berechne_referenziert; virtual;
						 PROCEDURE berechne_mitlaufen; virtual;

						FUNCTION  Punkt_innerhalb(DC:HDC;Punkt : Tpoint) : Byte; virtual;
						FUNCTION  Eigenschaften(Ap:Pwindowsobject) : boolean; virtual;
					 end;}

	PVektor = ^TVektor;{&TU27: Neuer Typ: Vektor mit verschiedener Darstellung}
	TVektor = object(TElement)
		Darstellung: Byte;
		relativ_zu_fuss: Boolean;
		constructor init(Position1, Position2: TPoint; LFarb, FFarb: TcoloR; Markiert_: Boolean; nparent: TForm);
		procedure Zeichnen(DC: HDC); virtual;
		procedure Loeschen(DC: HDC); virtual;
		//						PROCEDURE Berechne_Absolut; virtual;
		//						PROCEDURE Berechne_Referenziert; virtual;
		//						PROCEDURE Berechne_Mitlaufen; virtual;
		function Punkt_Innerhalb(DC: HDC; Punkt: TPoint): Byte; virtual;
		function Eigenschaften(AP: TForm): Boolean; virtual;
		procedure Element_Kopieren(var P: PElement); virtual;
	end;

	PFeder = ^TFeder;
	TFeder = object(TElement)
		breite,
    strichanzahl: Integer;
		constructor init(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);
		function Punkt_innerhalb(DC: HDC; Punkt: Tpoint): Byte; virtual;
		procedure Zeichnen(DC: HDC); virtual;
		procedure Loeschen(DC: HDC); virtual;
		procedure Element_Kopieren(var P: PElement); virtual;
  end;

	{%PK7 Einbau eines Reihenwiderstandes}
  PWiderstandkette = ^TWiderstandkette;
  TWiderstandkette = object(TElement)
		W_breite,
    W_laenge,
    W_anzahl: Integer;
    W_auto,
    l_auto,
    w_laenge_auto: Boolean;
    W_pos: TPointreal;
    f_l: Real48;
    w_anzahlbez: String[entry];
		zeiger_auf_anz: pointer;
    w_anzahl_alt: Integer;
		constructor init(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);
    function Punkt_innerhalb(DC: HDC; Punkt: Tpoint): Byte; virtual;
		procedure Get_autobreite;
		procedure Zeichnen(DC: HDC); virtual;
		procedure Loeschen(DC: HDC); virtual;
		procedure Element_Kopieren(var P: PElement); virtual;
    procedure zeigerinit; virtual;
    procedure berechne_absolut; virtual;
    procedure ausgabeinit; virtual;
    procedure resetposition; virtual;
  end;

	Pbitmapx = ^Tbitmapx;
	Tbitmapx = object(Telement)
		bildnr: Integer;
		bild: tbitmap;
		horizontal_gespiegelt, vertikal_gespiegelt: Boolean;
		breite, hoehe: Byte;
		constructor init(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);
		destructor DONE; virtual;
		{&ms3}
		procedure maske_erstellen;{&SB11: neu}
		function In_marke(Punkt: TPoint; var marke: PPoint; var op: TOperation;
			var Versatz: PPoint): Boolean; virtual;
		procedure Zeichnen(DC: HDC); virtual;
    procedure Loeschen(DC: HDC); virtual;
    procedure Element_Kopieren(var P: PElement); virtual;
	end;

  PKreis = ^TKreis;
  TKreis = object(Telement)
		constructor init(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);
		procedure Zeichnen(DC: HDC); virtual;
    procedure Loeschen(DC: HDC); virtual;
    procedure beleg_bereich(var bereich: Trect); virtual;
		function Punkt_innerhalb(DC: HDC; Punkt: Tpoint): Byte; virtual;
		procedure Element_Kopieren(var P: PElement); virtual;
  end;

	PUhr = ^TUhr;
  TUhr = object(TElement)
		constructor init(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);
    procedure Zeichnen(DC: HDC); virtual;
		procedure Loeschen(DC: HDC); virtual;
    procedure berechne_absolut; virtual;
		procedure berechne_referenziert; virtual;
    procedure berechne_mitlaufen; virtual;
		function Punkt_innerhalb(DC: HDC; Punkt: Tpoint): Byte; virtual;
    procedure beleg_bereich(var bereich: Trect); virtual;
		procedure Element_Kopieren(var P: PElement); virtual;
  end;

  PText = ^TText;
	Ttext = object(TElement)
		zeile: array[0..255] of Char;{&SB2: ge‰ndert}
		schriftart, schriftgroesse: array[0..25] of Char;{&SB2: neu}

		schriftgroessewert: Word;{&SB2: neu}
		schrift_fett: Boolean;{&SB2: neu}

		constructor init(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);
		{&ms2}
		function In_marke(Punkt: TPoint; var marke: PPoint; var op: TOperation;
			var Versatz: PPoint): Boolean; virtual;

		procedure Zeichnen(DC: HDC); virtual;
		procedure Loeschen(DC: HDC); virtual;
		procedure Element_Kopieren(var P: PElement); virtual;
	end;

	PSkala = ^TSkala;
	TSkala = object(TElement)
		ReferenzName: String[255];
		ReferenzPunkt: TVerb_Punkt;
		RichtungX: Boolean;
		Referenz: PPos_Struct;
		ReferenzNull: PPoint;
		StrichAbstand: Real48;
		SchriftHoehe: Integer;
		EinheitX, EinheitY: ShortString;
		EinheitPositionObenLinks, NullZeichnen, UnterteilungMehrZeichnen: Boolean;

		Exponent, ExponentStellen: Integer;
		TempStrichAbstand, ExponentFaktor: Extended;
		ExponentString: String;
		SkalierungFest: Boolean;

		constructor init(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);
		{&ms2}
		procedure Zeichnen(DC: HDC); virtual;
		procedure Loeschen(DC: HDC); virtual;
		procedure Zeichne_Marken(DC: HDC); virtual;
		procedure Loesche_Marken(DC: HDC); virtual;
		procedure BerechneSkala;
		function Punkt_innerhalb(DC: HDC; Punkt: Tpoint): Byte; virtual;
		procedure Element_Kopieren(var P: PElement); virtual;
		procedure ResetPosition; virtual;
	end;

	PBasisAusgabe = ^TBasisAusgabe;
	TBasisAusgabe = object(TElement)
		function In_marke(Punkt: TPoint; var marke: PPoint; var op: TOperation;
			var Versatz: PPoint): Boolean; virtual;
		procedure Zeichne_marken(DC: HDC); virtual;
		procedure Loesche_marken(DC: HDC); virtual;
		procedure Zeichne_Animation(DC: HDC); virtual;
		function GetPopUpMenu: HMenu; virtual;
		procedure zeichnen_v(DC: HDC); virtual;
		procedure loeschen_v(DC: HDC); virtual;
		procedure Verschiebe_cursor(DC: HDC; dx, dy: Integer; var posi_1, posi_2: TPoint; Shift: Boolean); virtual;
	end;

	PGrossanzeige = ^TGrossanzeige;
  TGrossanzeige = object(TBasisAusgabe)
		aus_var: TVarBezug;
    eigen: TGrossEigenRec;
		ZahlPos: Tpoint;
		Stift: HPen;
		FontRec: TLogFont;
		verhaeltnis: Real48;
    constructor init(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);
		destructor Done; virtual;{&CK5:neu}
    procedure Zeichnen(DC: HDC); virtual;
    procedure Zeichnen_v(DC: HDC); virtual;
		procedure Zeichne_Animation(DC: HDC); virtual;
    procedure Loeschen(DC: HDC); virtual;
    function Eigenschaften(Ap: TForm): Boolean; virtual;
		procedure AusgabeInit; virtual;
		function In_marke(Punkt: TPoint; var marke: PPoint; var op: TOperation;
      var Versatz: PPoint): Boolean; virtual;
		procedure Element_Kopieren(var P: PElement); virtual;

  end;

	(*!PScrollvar = ^TScrollvar;                        {&CK10a: neuer Objekttyp}!*)
	PSchieber = ^TSchieber;{&CK11a: neuer Objekttyp}
	TScrollvar = class(tScrollbar)
  public 
		FParent: Pschieber;
		(*							 alte_position:integer;*)

		procedure Init(AP: TForm; FP: PSchieber; ID, nX, nY, nW, nH: Integer; HBar: Boolean; SchieberTyp: Integer);
		procedure onchangeproc(Sender: TObject);
	end;
	TSchieber = object(TBasisAusgabe){&CK11b: neuer Objekttyp}
		sx, sy, sw, sh: Integer;
    eigen: TSchieberEigenRec;
    Stift: HPen;
		FontRec: TLogFont;
    S_Schieber: tScrollvar;
    Position: Integer;
		Textbreite: Integer;
    LDist, RDist: Integer;
    schrifthoehe, bezhoehe: Integer;
    Nur_Wert: Boolean;
    kommentar2: array[0..20] of Char;
		linkeStellung, rechteStellung: array[0..50] of Char;
    s_schieber_min, s_Schieber_max, s_schieber_position: Integer;
    startschieber: Boolean;
    constructor init(Position1, Position2: Tpoint;
			lfarb, ffarb: TcoloR; markiert_: Boolean; S_Typ: Integer; nparent: TForm; erstelle_scrollvar: Boolean);
    destructor Done; virtual;{&CK5:neu}
		procedure Zeichnen(DC: HDC); virtual;
    procedure Zeichnen_v(DC: HDC); virtual;
		procedure Zeichne_Animation(DC: HDC); virtual;
    procedure Zeichne_Text(DC: HDC); virtual;
		procedure Loeschen(DC: HDC); virtual;
		function Eigenschaften(Ap: TForm): Boolean; virtual;
    procedure AusgabeInit; virtual;
		function In_marke(Punkt: TPoint; var marke: PPoint; var op: TOperation;
			var Versatz: PPoint): Boolean; virtual;
    procedure Element_Kopieren(var P: PElement); virtual;
		function GetNewFont(pt: Integer; dick: Boolean): HFont;
	end;

	Pbenutzer_bitmap = ^Tbenutzer_bitmap;{&SB19: neu}
	Tbenutzer_bitmap = object(Telement)
		bild_datei: shortstring;
		bitmap_nr: Word;
		Bild_Breite, Bild_Hoehe: Word;
		bild: tbitmap;
		Bild_DC: HDC;
		horizontal_gespiegelt, vertikal_gespiegelt, alt_horizontal, alt_vertikal: Boolean;
		constructor init(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);
		destructor DONE; virtual;
		procedure maske_erstellen;{&SB11: neu}
		procedure spiegeln(horizontal, vertikal: Boolean);
    function In_marke(Punkt: TPoint; var marke: PPoint; var op: TOperation;
      var Versatz: PPoint): Boolean; virtual;
    procedure Zeichnen(DC: HDC); virtual;
    procedure Loeschen(DC: HDC); virtual;
		procedure Element_Kopieren(var P: PElement); virtual;
	end;

	Pdreieck = ^Tdreieck;{&SB99: neu}
	Tdreieck = object(Telement)
		winkel_links: Boolean;
		constructor INIT(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);
		{            PROCEDURE Zeichne_marken(DC :HDC); virtual;}
{            FUNCTION  In_marke(Punkt : TPoint; var marke : PPoint; var op : TOperation;
															 var Versatz : PPoint): boolean; virtual;}
		procedure Zeichnen(DC: HDC); virtual;
		procedure Loeschen(DC: HDC); virtual;
		procedure Element_Kopieren(var P: PElement); virtual;
		function Punkt_innerhalb(DC: HDC; Punkt: Tpoint): Byte; virtual;
	end;

	Pvideo = ^Tvideo;{&SB99: neu}
	Tvideo = object(Telement)
		VideoDatei: String[255];
		Video_Breite, Video_Hoehe: Integer;
		VideoOriginalgroesse: Boolean;
		VideoCounter, VideoIntervall: Extended;
		StartFrame: Longint;
		cVideo: TDCAVIPlayer;
		constructor INIT(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);
		destructor DONE; virtual;
		procedure Zeichnen(DC: HDC); virtual;
		procedure Loeschen(DC: HDC); virtual;
		function ErstelleVideo: Boolean;
		procedure Element_Kopieren(var P: PElement); virtual;
	end;

procedure z_Marke(DC: HDC; ausgabefenster: TForm; art: TVerb_typ; markiert_: Boolean; xzentrum, yzentrum: Integer; punktname: String; punktname_zeichnen: Boolean);
procedure l_Marke(DC: HDC; xzentrum, yzentrum: Integer);
procedure Markenrechteck(xzentrum, yzentrum: Integer; var Bereich: TRect);

  {&6}
  {******************************************************************}
  {********               Anfang                               ******}
	{********        %PK2 Erg‰nzungen zu Reihenelementen         ******}
	{******************************************************************}

  {******************************************************************}
  {********                 Ende                               ******}
  {********        %PK2 Erg‰nzungen zu Reihenelementen         ******}
	{******************************************************************}

function Varnum(Name: shortstring): Integer;

const 
	markenbreite = 7;
{ die Konstanten wurden in Pakconst velegt
      id_fed_breite = 3150;
			id_fed_anzahl = 3155;
      id_vek_x = 3100;
			id_vek_y = 3105;
      id_vek_fx = 3110;
      id_vek_fy = 3115;
      id_breite_bez = 3120;
			id_breite_f   = 3125;
			id_dreh_anf = 3126;
			id_dreh_mitte = 3127;
			id_laenge = 3130;
			id_uhr_t  = 3200;
      id_uhr_f  = 3210;
			id_textzeile = 3500;}

  id_d_vektor: PChar = ('D_Vektor');
  {      id_d_vektor_neu : PChar=('D_Vektor_Neu');   }
  id_d_feder: PChar = ('d_feder');
  id_d_bitmap: PChar = ('d_bitmap');
  id_d_uhr: PChar = ('d_uhr');
	id_d_text: PChar = ('d_text');
	id_d_pfeil: PChar = ('d_breitpfeil');
  id_d_vektor_Reihe: PChar = ('D_Vektor_Reihe');
  id_d_Widerstandkette: PChar = ('D_Widerstandkette');
  id_d_benutzer_bitmap: PChar = ('d_benutzer_bitmap');
  {&1}


(*! const
{Registerungs-Rekord f¸r Stream zur Speicherung der Kollektion:}
 RElement : TStreamRec=( ObjType : 1001;
												VmtLink : Ofs(TypeOF(TElement)^);
												load    : @TElement.load;
												store   : @TElement.store);
RZLinie : TStreamRec=( ObjType : 1002;
												VmtLink : Ofs(TypeOF(TZLinie)^);
												load    : @TZLinie.load;
                        store   : @TZLinie.store);
RZRechteck : TStreamRec=( ObjType : 1003;
                        VmtLink : Ofs(TypeOF(TZRechteck)^);
												load    : @TZRechteck.load;
												store   : @TZRechteck.store);
RVektor : TStreamRec=( ObjType : 1004;
                        VmtLink : Ofs(TypeOF(TVektor)^);
                        load    : @TVektor.load;
                        store   : @TVektor.store);
RFeder : TStreamRec=( ObjType : 1005;
                        VmtLink : Ofs(TypeOF(TFeder)^);
                        load    : @TFeder.load;
												store   : @TFeder.store);
Rbitmap : TStreamRec=( OBjType : 1006;
												VmtLink : Ofs(TypeOF(Tbitmap)^);
												load    : @Tbitmap.load;
												store   : @Tbitmap.store);

RKreis : TStreamRec=( OBjType : 1007;
                        VmtLink : Ofs(TypeOF(TKreis)^);
												load    : @TKreis.load;
												store   : @TKreis.store);

RUhr   : TStreamRec=( OBjType : 1008;
                        VmtLink : Ofs(TypeOF(TUhr)^);
												load    : @TUhr.load;
												store   : @TUhr.store);

RText  : TStreamRec=( OBjType : 1009;
												VmtLink : Ofs(TypeOF(TText)^);
												load    : @Ttext.load;
                        store   : @Ttext.store);

RGrossanzeige:TStreamRec=( OBjType : 1010;
												VmtLink : Ofs(TypeOF(TGrossanzeige)^);
                        load    : @TGrossanzeige.load;
												store   : @TGrossanzeige.store);

RPfeil : TStreamRec=( OBjType : 1013;
												VmtLink : Ofs(TypeOF(TPfeil)^);
												load    : @TPfeil.load;
                        store   : @TPfeil.store);

{Registerungs-Rekord f¸r Stream zur Speicherung der Kollektion:}
{RElt_Item : TStreamRec=( ObjType : 1017;
                        VmtLink : Ofs(TypeOF(TElt_Item)^);
												load    : @TElt_Item.load;
                        store   : @TElt_Item.store);
RPosition_Reihe : TStreamRec=( ObjType : 1016;
                        VmtLink : Ofs(TypeOF(TPosition_Reihe)^);
                        load    : @TPosition_Reihe.load;
                        store   : @TPosition_Reihe.store);
RElement_Reihe : TStreamRec=( ObjType : 1014;
												VmtLink : Ofs(TypeOF(TElement_Reihe)^);
												load    : @TElement_Reihe.load;
												store   : @TElement_Reihe.store);
RVektor_Reihe : TStreamRec=( ObjType : 1015;
												VmtLink : Ofs(TypeOF(TVektor_Reihe)^);
												load    : @TVektor_Reihe.load;
                        store   : @TVektor_Reihe.store);}
RWiderstandKette : TStreamRec=( ObjType : 1018;
												VmtLink : Ofs(TypeOF(TWiderstandkette)^);
												load    : @TWiderstandkette.load;
												store   : @TWiderstandkette.store);

RSchieber   : TStreamRec=( OBjType : 1021;                      {&CK13}
												VmtLink : Ofs(TypeOF(TSchieber    )^);
												load    : @TSchieber.load;
												store   : @TSchieber.store); !*)

  {&2}

var 
  varliste: pVAR_LISTE;
  {%PK globale Variable eingef¸hrt um das Stempeln leichter zu ermˆglichen}
	Stempel_ein_glob: Boolean;
  {%PK 20 neue Variable um LadeRoutinen umschalten zu kˆnnen}
  {Altes_Pakma_Format:boolean;}

  LoadTGEdit: TForm;{&CK14a:neue Variable}
  Paint_Akt_Schieber: PSchieber;{&CK15a:neue Variable}
  ignore_defwnd: Boolean;{&CK-}

implementation

uses fpakout, pakmain, paksave, fegross, feschieb, fetaster, feschalt, feigen, relem, pakgraf, pakbalk;

(*const markenbreite = 7;
{ die Konstanten wurden in Pakconst velegt
      id_fed_breite = 3150;
			id_fed_anzahl = 3155;
      id_vek_x = 3100;
			id_vek_y = 3105;
      id_vek_fx = 3110;
      id_vek_fy = 3115;
			id_breite_bez = 3120;
			id_breite_f   = 3125;
			id_dreh_anf = 3126;
			id_dreh_mitte = 3127;
      id_laenge = 3130;
      id_uhr_t  = 3200;
      id_uhr_f  = 3210;
			id_textzeile = 3500;}

			id_d_vektor : PChar=('D_Vektor');
{      id_d_vektor_neu : PChar=('D_Vektor_Neu');   }
			id_d_feder : PChar=('d_feder');
			id_d_bitmap : PChar=('d_bitmap');
			id_d_uhr   : PChar=('d_uhr');
			id_d_text  : PChar=('d_text');
      id_d_pfeil : PChar=('d_breitpfeil');
			id_d_vektor_Reihe : PChar=('D_Vektor_Reihe');
			id_d_Widerstandkette : PChar=('D_Widerstandkette');
      {&1}
*)

{%PK2 Anfang}
{%PK2 Ende}
{&5}

{ ********************** }
{ * Versch. Prozeduren * }
{ ********************** }

procedure z_Marke(DC: HDC; ausgabefenster: TForm; art: TVerb_typ; markiert_: Boolean; xzentrum, yzentrum: Integer; punktname: String; punktname_zeichnen: Boolean);
var
	x1, y1, x2, y2, markenhalbe: Integer;
  alterstift,
  stift: Hpen;
  pinsel, alterpinsel: hbrush;
  lopin: TLogbrush;
  Text: array[0..255] of Char;
begin
  markenhalbe := markenbreite div 2;
  x1 := xzentrum - markenhalbe;
  y1 := yzentrum - markenhalbe;
  x2 := xzentrum + markenhalbe;
  y2 := yzentrum + markenhalbe;


  if markiert_ then
	begin
    stift := createPen(ps_solid, 1,f_rot);
		lopin.lbstyle := bs_solid;
    lopin.lbcolor := f_rot;
    pinsel := createbrushindirect(lopin);
    alterstift := selectobject(DC, stift);
    alterpinsel := selectobject(DC, pinsel);
		rectangle(DC, x1 - 1,y1 - 1,x2 + 1,y2 + 1);
    selectobject(DC, alterstift);
    deleteobject(stift);
    stift := createPen(ps_solid, 1,f_weiss);
		alterstift := selectobject(DC, stift);
  end
  else
	begin
    stift := createPen(ps_solid, 1,f_weiss);
    lopin.lbstyle := bs_solid;
    lopin.lbcolor := f_weiss;
    pinsel := createbrushindirect(lopin);
    alterstift := selectobject(DC, stift);
    alterpinsel := selectobject(DC, pinsel);
    selectobject(DC, alterstift);
    deleteobject(stift);
    stift := createPen(ps_solid, 1,f_schwarz);
    alterstift := selectobject(DC, stift);
  end;
  if punktname_zeichnen and (punktname <> '') and not (tgedit(ausgabefenster).werkzeug in [ed_ziehen..ed_ziehen_alu, ed_verschieben]) then
  begin
    strpcopy(Text, punktname);
		zeichne_outlinedtext_pt(DC, point(xzentrum, yzentrum - 15), Text, pakmaform.marken_farbe, clblack, 15,ta_left, True);
  end;
  case art of
    fixiert:
		begin
      moveto(DC, x1, y1);
      lineto(DC, x2, y2);
      moveto(DC, x2, y1);
      lineto(DC, x1, y2);
    end;
		absolut,
    relativ:
    begin
			rectangle(DC, x1, y1, x2, y2);
    end;
    mitbewegen:
    begin
      moveto(DC, xzentrum, y1);
      lineto(DC, xzentrum, y2);
      moveto(DC, x1, yzentrum);
      lineto(DC, x2, yzentrum);
    end;
		referenz:
    begin
      moveto(DC, xzentrum, y1);
      lineto(DC, x1, yzentrum);
      lineto(DC, xzentrum, y2);
      lineto(DC, x2, yzentrum);
			lineto(DC, xzentrum, y1);
    end;
  end;
  selectobject(DC, alterstift);
  selectobject(DC, alterpinsel);
  deleteobject(stift);
  deleteobject(pinsel);
end;

procedure l_Marke(DC: HDC; xzentrum, yzentrum: Integer);
var
  x1, y1, x2, y2, markenhalbe: Integer;
  alterstift,
  stift: Hpen;
  pinsel, alterpinsel: hbrush;
  lopin: TLogbrush;
	recht: Trect;
begin
  stift := createPen(ps_solid, 1,f_weiss);
  lopin.lbstyle := bs_solid;
  lopin.lbcolor := f_weiss;
  pinsel := createbrushindirect(lopin);
  alterstift := selectobject(DC, stift);
  alterpinsel := selectobject(DC, Pinsel);

	markenhalbe := markenbreite div 2;
  x1 := xzentrum - markenhalbe;
  y1 := yzentrum - markenhalbe;
  x2 := xzentrum + markenhalbe;
  y2 := yzentrum + markenhalbe;
  Rechteck(x1, y1, x2, y2, recht);
  rectangle(DC, recht.left - 1,recht.top - 1,recht.right + 1,recht.bottom + 2);
  selectobject(DC, alterstift);
  selectobject(DC, alterpinsel);
  deleteobject(stift);
  deleteobject(pinsel);
end;


procedure Markenrechteck(xzentrum, yzentrum: Integer; var Bereich: TRect);
var 
  x1, y1, x2, y2, markenhalbe: Integer;
begin
	markenhalbe := markenbreite div 2;
  x1 := xzentrum - markenhalbe;
  y1 := yzentrum - markenhalbe;
  x2 := xzentrum + markenhalbe;
  y2 := yzentrum + markenhalbe;
  Rechteck(x1, y1, x2, y2, Bereich);
end;


function Varnum(Name: shortstring): Integer;
begin
  Varnum := varlistFeld^.Get_VarNr(Name);
end;

{var i : integer;
		gefunden : boolean;
BEGIN
	i := 0;
	gefunden := false;
	repeat
    inc(i);
    if trim(varliste.name[i]) = trim(Name) then
		begin
			varnum := i;
			gefunden := true;
    end;
  until gefunden or (i > Variable_MaxAnzahl);
  if not(gefunden) then varnum := 0;
END;} {Varnum}

{ ***************** }
{ *   TPosition   * }
{ ***************** }
constructor TPosition.init;
begin{init}
  (*! TObject.init; !*)
  st.typ := fixiert;
  st.f_x := 1;
  st.f_y := 1;
  st.f_xb := 1;{&CK1: Neue Zeile. Initialisierung kann nicht schaden}
  st.f_yb := 1;{&CK1: Neue Zeile. Initialisierung kann nicht schaden}
  st.null.x := 0;
  st.null.y := 0;
	st.null_noch_setzen := True;
  st.xbez := '*';

{&CK1: Fehlende Initialisierungen hinzugefÅgt. (ab st.ybez)
   Die Initialisierung der Strings ist NOTWENDIG, da sonst die LÑnge
   (die im ersten Byte steht) mit einem Zufallswert belegt sein kînnte,
   der die per Definition zulÑssige LÑnge (entry) Åberschreitet und
	 Funktionen, die mit solchen Zufallsstrings aufgerufen werden, zu
	 Fehlern fÅhren kînnen.}
	st.ybez := '*';
	st.xskaltyp := nicht;
	st.xskal := '*';
	st.xgraphbez_x := '*';
	st.xFenster := 0;
	st.yskaltyp := nicht;
	st.yskal := '*';
	st.ygraphbez_x := '*';
	st.yFenster := 0;{&CK1...ENDE}

	new(st.zeiger_ref);
	new(st.zeiger_auf_x);
	new(st.zeiger_auf_y);
	st.zeiger_ref := NIL;
	st.zeiger_auf_x := NIL;
	st.zeiger_auf_y := NIL;
	st.ref_pol := False;
end;{init}

destructor Tposition.done;
begin
	dispose(st.zeiger_ref);
	dispose(st.zeiger_auf_x);
  dispose(st.zeiger_auf_y);
  (*!  TObject.free; !*)
end;


procedure TPosition.Zeigerinit;
var
  i: Integer;
  gef: Boolean;
  dims: TIndexArray;
begin{zeigerinit}
	if (st.typ = absolut) or (st.typ = relativ) then
  begin{ if }
    {zun‰chst Zeiger f¸r x-Koordinate festlegen:}
    st.zeiger_x := 0;
    st.zeiger_y := 0;

    for i := 1 to 10 do dims[i] := 0;
    i := 0;
    gef := False;
    repeat
			inc(i);
      if gross(trim(NurVarName(Feld^.VarName[i]))) = gross(NurVarName(st.xbez)) then
      begin
				st.zeiger_x := i;
        gef := True;
        {%PK4}
				Feld^.Indexstring_to_Array(st.xbez, dims);
				st.zeiger_auf_x := Feld^.Zeiger_Auf_ArrayValue(i, dims);
        {}
      end;
    until gef or (i >= Variable_MaxAnzahl);
		if not (gef) then
    begin
      st.zeiger_x := 0;
      st.zeiger_auf_x := NIL;
    end;



    {jetzt entsprechend f¸r y-Koordinate:}
    for i := 1 to 10 do dims[i] := 0;
    i := 0;
    gef := False;
    repeat
			inc(i);
      if gross(trim(NurVarName(Feld^.VarName[i]))) = gross(NurVarName(st.ybez)) then
      begin
        st.zeiger_y := i;
        gef := True;
				{%PK4}
				Feld^.Indexstring_to_Array(st.ybez, dims);
				st.zeiger_auf_y := Feld^.Zeiger_Auf_ArrayValue(i, dims);
				{}
			end;
		until gef or (i >= Variable_MaxAnzahl);
		if not (gef) then
		begin
			st.zeiger_y := 0;
			st.zeiger_auf_y := NIL;
		end;
	end;
end;{zeigerinit}

procedure TPosition.bild_k(var punkt: Tpoint);
var
	Code: Integer;
	xx, yy, w, wertxr, wertyp: Real48;
begin{bild_k}
	if st.zeiger_auf_x <> NIL then xx := Real48(st.zeiger_auf_x^)
	else if (st.xbez = konstant) or
		(st.xbez = konstant2) then xx := 1
	else val(st.xbez, xx, code);
	if st.zeiger_auf_y <> NIL then yy := Real48(st.zeiger_auf_y^)
	else if (st.ybez = konstant) or
		(st.ybez = konstant2) then yy := 1
	else val(st.ybez, yy, code);
(*if (abs(xx)<1e-9) then xx:=0; if (abs(yy)<1e-9) then yy:=0;     {&CK-}
if (abs(xx)>1e9) then if xx<0 then xx:=1e-9 else xx:=1e9;       {&CK-}
if (abs(yy)>1e9) then if yy<0 then yy:=1e-9 else yy:=1e9;       {&CK-}*)
	case st.typ of
		absolut:
		begin
			if (st.xbez = konst) then wertxr := st.f_xb else wertxr := st.f_xb * xx;
			if (st.ybez = konst) then wertyp := st.f_yb else wertyp := st.f_y * yy + PhiNull;
			if wertxr < 0 then
			begin
				wertxr := -wertxr;
				wertyp := 180 + wertyp;
			end;
			if st.ref_pol then
			begin
				if st.null_noch_setzen then
				begin
					w := st.null.x + wertxr * sin(wertyp / 180 * pi);
				end
				else
				begin
					if st.ref_index <> -1 then w := st.zeiger_ref^.x{+ st.ref_dx} + wertxr * cos(wertyp / 180 * pi)
					else w := st.null.x + wertxr * cos(wertyp / 180 * pi);
				end;
				{                if (w>1e6) then w:=1e6;   {&CK-: Das kann ja nicht funktionieren! Punkt.Y ist INTEGER!}
				if (w > maxint) then w := maxint;{&CK-: dto. fÅr alle jetztigen MAXINT}
				if (w < -maxint) then w := -maxint;
				punkt.x := round(w);
				if st.null_noch_setzen then
				begin
					w := st.null.y - wertxr * sin(wertyp / 180 * pi);
				end
				else
				begin
					if st.ref_index <> -1 then w := st.zeiger_ref^.y{+ st.ref_dx} - wertxr * sin(wertyp / 180 * pi)
					else w := st.null.y - wertxr * sin(wertyp / 180 * pi);
				end;
				{                if (w>1e6) then w:=1e6;   {&CK-: Das kann ja nicht funktionieren! Punkt.Y ist INTEGER!}
				if (w > maxint) then w := maxint;{&CK-: dto. fÅr alle jetztigen MAXINT}
				if (w < -maxint) then w := -maxint;
				punkt.y := round(w);
			end
			else
			begin
				if (st.xbez = konst) then
				{wenn nicht Verkn¸pfungspunkt absolut und Eintrag: [ konstant ]}
				begin
					if not st.null_noch_setzen then
					begin
						if st.ref_index <> -1 then w := st.zeiger_ref^.x{+ st.ref_dx} + st.f_x
						else w := st.null.x + st.f_x;
						{                if (w>1e6) then w:=1e6;   {&CK-: Das kann ja nicht funktionieren! Punkt.Y ist INTEGER!}
						if (w > maxint) then w := maxint;{&CK-: dto. fÅr alle jetztigen MAXINT}
						if (w < -maxint) then w := -maxint;
						punkt.x := round(w);
					end;
				end
				else
				begin
					if st.ref_index <> -1 then w := st.zeiger_ref^.x{+ st.ref_dx} + st.f_xb * xx
					else w := st.null.x + st.f_xb * xx;
					{                if (w>1e6) then w:=1e6;   {&CK-: Das kann ja nicht funktionieren! Punkt.Y ist INTEGER!}
					if (w > maxint) then w := maxint;{&CK-: dto. fÅr alle jetztigen MAXINT}
					if (w < -maxint) then w := -maxint;
					punkt.x := round(w);
				end;
				if (st.ybez = konst) then
				begin
					if not st.null_noch_setzen then
					begin
						if st.ref_index <> -1 then w := st.zeiger_ref^.y{+ st.ref_dx} + st.f_y
						else w := st.null.y + st.f_y;
						if (w > maxint) then w := maxint;
						if (w < -maxint) then w := -maxint;
						punkt.y := round(w);
					end;
				end
				else
				begin
					if st.ref_index <> -1 then w := st.zeiger_ref^.y{+ st.ref_dy} - st.f_yb * yy
					else w := st.null.y - st.f_yb * yy;
					if (w > maxint) then w := maxint;
					if (w < -maxint) then w := -maxint;
					punkt.y := round(w);
				end;
			end;
		end;
		relativ:
		begin
			if not (st.xbez = konst) then
			begin
        w := punkt.x + st.f_xb * xx;
        if (w > maxint) then w := maxint;
        if (w < -maxint) then w := -maxint;
        punkt.x := round(w);
			end;
      if not (st.ybez = konst) then
      begin
        w := punkt.y - st.f_yb * yy;
        if (w > maxint) then w := maxint;
        if (w < -maxint) then w := -maxint;
        punkt.y := round(w);
      end;
    end;
    referenz:
		begin
      punkt.x := st.zeiger_ref^.x + st.ref_dx;
      punkt.y := st.zeiger_ref^.y + st.ref_dy;
    end;
  end;
end;{bild_k}

procedure TPosition.bild_uhr(radi: Integer; var punkt2: Tpoint);
var
	anteil: real48;
begin{bild_uhr}
  {&ms0}
  {  anteil := varvalue[st.zeiger_x]/st.f_x;}
  if st.zeiger_auf_x = NIL then
  begin
    punkt2.x := 0;
    punkt2.y := 0;
		exit;
	end;
  anteil := Real48(st.zeiger_auf_x^) / st.f_x;
  punkt2.x := round(sin(anteil * 2 * pi) * radi);
  punkt2.y := round(-cos(anteil * 2 * pi) * radi);
end;{bild_uhr}

{***********************************************************************}
{********               Anfang                                    ******}
{********        %PK2 Erg‰nzungen zu Dialogen der Reihenelemente  ******}
{***********************************************************************}
{***********************************************************************}
{********                 Ende                                    ******}
{********        %PK2 Erg‰nzungen zu Dialogen der Reihenelemente  ******}
{***********************************************************************}



{&28}

{ ***************** }
{ *   TElement    * }
{ ***************** }


constructor TElement.Init(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);
begin
  TObject.Create;
  s_s := new(pposition, init);
	s_s^.st.ref_index := -1;
	e_s := new(pposition, init);
	e_s^.st.ref_index := -1;
	markiert := markiert_;
	startpos := Position1;
	startp_alt := Position1;
	endpos := Position2;
	endp_alt := Position2;	
	l_farbe := lfarb;
	l_farbe_alt := lfarb;
	f_farbe := ffarb;
	f_farbe_alt := ffarb;
	l_breite := 2;
	s_markiert := False;
	e_markiert := False;
	s_nullpunkt.markiert := False;
	e_nullpunkt.markiert := False;
	polar := False;{%PK6}
	stempeln := False;{%PK}

	liniendicke := aktuell_liniendicke;{&SB102: neu}
	linienmuster := aktuell_linienmuster;

	fparent := nparent;
	Name := 'N/A';
	in_hintergrund_zeichnen := True;
	berechnend := False;
	sichtbar := True;
	Ebene := TGEdit(FParent).AktiveEbene;
	AltIndex := -1;
	AltName := '';
	s_s.PhiNull := 0;
	e_s.PhiNull := 0;
end;

destructor TElement.done;
begin
	if s_s <> NIL then dispose(s_s);{&SB29: neu}
	if e_s <> NIL then dispose(e_s);

	(*! TObject.done; !*)
end;

procedure TElement.Zeichnen(DC: HDC);
begin
end;

procedure TElement.Loeschen(DC: HDC);
begin
end;

procedure TElement.zeichne_animation(DC: HDC);
var
	puffer1, puffer2: Tpoint;
begin
	if not sichtbar then exit;

	if not pakmaform.global_zwischenspeichern then
	{&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
	begin
		puffer1 := startpos;{Neue Koordinaten sichern}
		puffer2 := endpos;

		startpos := puffer_start;{alte Koordinaten aufnehmen}
		endpos := puffer_end;
		if not in_hintergrund_zeichnen then
		begin
			if not (Stempeln and stempel_ein_glob) then loeschen(DC);{Alte Position lˆschen}
			startpos := puffer1;{Neue Koordinaten aufnehmen}
			endpos := puffer2;
			zeichnen(DC);
		end;
	end;
end;

procedure TElement.Anzahl_bestimmen;
begin
end;

procedure TElement.Anzahl_bestimmen2;
begin
end;

procedure TElement.Berechne_absolut;
begin{berechne_absolut}
  if berechnend then exit;
  berechnend := True;
(*	puffer_start := startpos;
	puffer_end   := endpos;*)

  if (s_s^.st.typ = relativ) then s_s^.bild_k(startpos)
  else if (s_s^.st.typ = absolut) then
  begin
    if not s_s.st.null_noch_setzen and (s_s.st.ref_index <> -1) then if s_s.st.ref_index = tgedit(fparent).liste.indexof(@self) then e_s.bild_k(endpos)
      else
      begin
        pelement(tgedit(fparent).liste.items[s_s.st.ref_index]).berechne_absolut;
				pelement(tgedit(fparent).liste.items[s_s.st.ref_index]).berechne_referenziert;
        pelement(tgedit(fparent).liste.items[s_s.st.ref_index]).berechne_mitlaufen;
        pelement(tgedit(fparent).liste.items[s_s.st.ref_index]).selbstbezug_berechnen;
      end;
    s_s^.bild_k(startpos);
  end;

  if (e_s^.st.typ = relativ) then e_s^.bild_k(endpos)
  else if (e_s^.st.typ = absolut) then
  begin
    if not e_s.st.null_noch_setzen and (e_s.st.ref_index <> -1) then if e_s.st.ref_index = tgedit(fparent).liste.indexof(@self) then s_s.bild_k(startpos)
      else
      begin
        pelement(tgedit(fparent).liste.items[e_s.st.ref_index]).berechne_absolut;
        pelement(tgedit(fparent).liste.items[e_s.st.ref_index]).berechne_referenziert;
        pelement(tgedit(fparent).liste.items[e_s.st.ref_index]).berechne_mitlaufen;
        pelement(tgedit(fparent).liste.items[e_s.st.ref_index]).selbstbezug_berechnen;
      end;
    e_s^.bild_k(endpos);
  end;
  berechnend := False;
end;{berechne_absolut}

procedure TElement.Berechne_referenziert;
begin{berechne_referenziert}
  if berechnend then exit;
  berechnend := True;
  if s_s <> NIL then if (s_s^.st.typ = referenz) then
    begin
      if (s_s.st.ref_index <> -1) then if s_s.st.ref_index = tgedit(fparent).liste.indexof(@self) then e_s.bild_k(endpos)
        else
        begin
          pelement(tgedit(fparent).liste.items[s_s.st.ref_index]).berechne_absolut;
          pelement(tgedit(fparent).liste.items[s_s.st.ref_index]).berechne_referenziert;
          pelement(tgedit(fparent).liste.items[s_s.st.ref_index]).berechne_mitlaufen;
          pelement(tgedit(fparent).liste.items[s_s.st.ref_index]).selbstbezug_berechnen;
        end;
      s_s^.bild_k(startpos);
    end;
  if e_s <> NIL then if (e_s^.st.typ = referenz) then
    begin
      if (e_s.st.ref_index <> -1) then if e_s.st.ref_index = tgedit(fparent).liste.indexof(@self) then s_s.bild_k(startpos)
        else
        begin
          pelement(tgedit(fparent).liste.items[e_s.st.ref_index]).berechne_absolut;
          pelement(tgedit(fparent).liste.items[e_s.st.ref_index]).berechne_referenziert;
          pelement(tgedit(fparent).liste.items[e_s.st.ref_index]).berechne_mitlaufen;
          pelement(tgedit(fparent).liste.items[e_s.st.ref_index]).selbstbezug_berechnen;
        end;
      e_s^.bild_k(endpos);
    end;
  berechnend := False;
end;{berechne_referenziert}

procedure TElement.Berechne_mitlaufen;
begin{berechne_mitlaufen}
  if s_s^.st.typ = mitbewegen then
  begin{start mitbewegt}
    startpos.x := endpos.x + s_s^.st.ref_dx;
    startpos.y := endpos.y + s_s^.st.ref_dy;
  end
  {start mitbewegt}
  else if e_s^.st.typ = mitbewegen then
  begin{ende mitbewegt}
    endpos.x := startpos.x + e_s^.st.ref_dx;
    endpos.y := startpos.y + e_s^.st.ref_dy;
  end;{ende mitbewegt}
end;{berechne_mitlaufen}

procedure telement.selbstbezug_berechnen;
begin
  if (s_s.st.typ in [absolut, referenz]) and (s_s.st.ref_index <> -1) and (s_s.st.ref_index = tgedit(fparent).liste.indexof(@self)) then s_s^.bild_k(startpos);
  if (e_s.st.typ in [absolut, referenz]) and (e_s.st.ref_index <> -1) and (e_s.st.ref_index = tgedit(fparent).liste.indexof(@self)) then e_s^.bild_k(endpos);
end;

procedure TElement.mitbeweg;{wird von TGEdit aus Pakout aufgerufen}
{PK4:auselagert aus Pakout in Element,
					 hatte meiner Meinung nach dort sowieso nichts zu suchen!
					 War eine Vergewaltigung des Objektorientierten Programmierstils!}
begin{TElement.mitbeweg}
  if s_s^.st.typ = mitbewegen then
  begin
    s_s^.st.ref_dx := startpos.x - endpos.x;
    s_s^.st.ref_dy := startpos.y - endpos.y;
  end;
  if e_s^.st.typ = mitbewegen then
  begin
    e_s^.st.ref_dx := endpos.x - startpos.x;
    e_s^.st.ref_dy := endpos.y - startpos.y;
  end;
end;{TElement.mitbeweg}

procedure TElement.fit_ganze_reihe;
begin
end;

procedure TElement.fit_Elt_Item;
begin
end;

procedure TElement.einfuegen_fit;
begin
end;

procedure TElement.ziehen_fit;
begin
end;

procedure TElement.get_pos;
begin
end;

procedure TElement.zeichnen_v(DC: HDC);
begin{zeichnen_v}
  zeichnen(DC);
end;{zeichnen_v}

procedure TElement.Loeschen_v(DC: HDC);
begin{Loeschen_v}
  Loeschen(DC);
end;{Loeschen_v}

procedure TElement.Loeschen_alt(DC: HDC);
var 
  mem_start, mem_end: TPoint;
begin{Loeschen_alt}
  mem_start := startpos;
  mem_end := endpos;
  startpos := startp_alt;
  endpos := endp_alt;
  Loeschen(DC);
  startpos := mem_start;
  endpos := mem_end;
end;{Loeschen_alt}

procedure TElement.Zeichne_marken(DC: HDC);
var
	stift, altstift: Hpen;
begin{Zeichne_marken}
	if not sichtbar then exit;
	zeichne_elementname(dc);
	if s_markiert and e_markiert then
	{ Kˆnnte durch Einladen passieren, }
	begin{ darf aber auf keinen Fall passieren }
		s_markiert := False;{ f¸hrt zu Systemabsturz }
		e_markiert := False;
	end;
	z_marke(DC, fparent, s_s^.st.typ, s_markiert, startpos.x, startpos.y, 'P1', s_markiert);
	if not (typ in [ed_bitmap, ed_benutzer_bitmap, ed_text, ed_video]) then z_marke(DC, fparent, e_s^.st.typ, e_markiert, endpos.x, endpos.y, 'P2', e_markiert);
	if not (tgedit(fparent).werkzeug in [ed_ziehen..ed_ziehen_alu, ed_verschieben]) then if (tgedit(fparent).bezug_index <> -1) and
			(pelement(tgedit(fparent).liste.items[tgedit(fparent).bezug_index]) = @self) then
		begin
			if pakmaform.global_zwischenspeichern then
			begin
				case tgedit(fparent).bezug_punkt of
					startp: tgedit(fparent).animations_canvas.draw(startpos.x - 10,startpos.y - 2,masterpunkt_bmp);
					endp: tgedit(fparent).animations_canvas.draw(endpos.x - 10,endpos.y - 2,masterpunkt_bmp);
					reihe_endp: tgedit(fparent).animations_canvas.draw(pvektor_reihe(@self).reihe_endpos.x - 10,pvektor_reihe(@self).reihe_endpos.y - 2,masterpunkt_bmp);
				end;
      end
      else
      begin
        case tgedit(fparent).bezug_punkt of
          startp: zeichne_bitmap_transparent(dc, startpos.x - 10,startpos.y - 2,masterpunkt_bmp, clwhite);
          endp: zeichne_bitmap_transparent(dc, endpos.x - 10,endpos.y - 2,masterpunkt_bmp, clwhite);
          reihe_endp: zeichne_bitmap_transparent(dc, pvektor_reihe(@self).reihe_endpos.x - 10,pvektor_reihe(@self).reihe_endpos.y - 2,masterpunkt_bmp, clwhite);
        end;
			end;
    end;
  zeichne_nullpunkt(dc, markierte);
  zeichne_nachlaeufer(dc);
end;{Zeichne_marken}

procedure TElement.Markiert_false;
begin
  markiert := False;
  s_markiert := False;
  e_markiert := False;
  s_nullpunkt.markiert := False;
  e_nullpunkt.markiert := False;
end;

function TElement.ist_Markiert: Boolean;
begin
  if s_markiert or e_markiert then ist_Markiert := True
  else ist_Markiert := False;
end;

procedure TElement.Loesche_marken(DC: HDC);
var
	x, y: Integer;
	rechteck: trect;
begin{Loesche_marken}
	if not sichtbar then exit;
	x := startpos.x;
	y := startpos.y;
	l_marke(DC, x, y);
	x := endpos.x;
	y := endpos.y;
	l_marke(DC, x, y);
	if not (tgedit(fparent).werkzeug in [ed_ziehen..ed_ziehen_alu, ed_verschieben]) then if not pakmaform.global_zwischenspeichern then
		begin
			if (tgedit(fparent).bezug_index <> -1) and (pelement(tgedit(fparent).liste.items[tgedit(fparent).bezug_index]) = @self) then
			begin
				case tgedit(fparent).bezug_punkt of
					startp: rechteck := rect(startpos.x - 10,startpos.y - 2,startpos.x + 2,startpos.y + 9);
					endp: rechteck := rect(endpos.x - 10,endpos.y - 2,endpos.x + 2,endpos.y + 9);
					reihe_endp: rechteck := rect(pvektor_reihe(@self).reihe_endpos.x - 10,pvektor_reihe(@self).reihe_endpos.y - 2,pvektor_reihe(@self).reihe_endpos.x + 2,pvektor_reihe(@self).reihe_endpos.y + 9);
				end;
				invalidaterect(fparent.handle, @rechteck, True);
			end;
			if (s_s.st.typ = absolut) and not s_s.st.null_noch_setzen then
			begin
				rechteck := rect(minimum(startpos.x, s_s.st.null.x), minimum(startpos.y, s_s.st.null.y), maximum(startpos.x, s_s.st.null.x), maximum(startpos.y, s_s.st.null.y));
				invalidaterect(fparent.handle, @rechteck, True);
        rechteck := rect(s_s.st.null.x - 2,s_s.st.null.y - 2,s_s.st.null.x + 17,s_s.st.null.y + 12);
        invalidaterect(fparent.handle, @rechteck, True);
      end;
      if (e_s.st.typ = absolut) and not e_s.st.null_noch_setzen then
      begin
        rechteck := rect(minimum(endpos.x, e_s.st.null.x), minimum(endpos.y, e_s.st.null.y), maximum(endpos.x, e_s.st.null.x), maximum(endpos.y, e_s.st.null.y));
        invalidaterect(fparent.handle, @rechteck, True);
				rechteck := rect(e_s.st.null.x - 2,e_s.st.null.y - 2,e_s.st.null.x + 17,e_s.st.null.y + 12);
        invalidaterect(fparent.handle, @rechteck, True);
      end;
      if s_s.st.typ = referenz then
      begin
        case s_s.st.ref_punkt of
          startp: rechteck := rect(minimum(startpos.x, pelement(tgedit(fparent).liste.items[s_s^.st.ref_index]).startpos.x),
              minimum(startpos.y, pelement(tgedit(fparent).liste.items[s_s^.st.ref_index]).startpos.y),
              maximum(startpos.x, pelement(tgedit(fparent).liste.items[s_s^.st.ref_index]).startpos.x), maximum(startpos.y, pelement(tgedit(fparent).liste.items[s_s^.st.ref_index]).startpos.y));
          endp: rechteck := rect(minimum(startpos.x, pelement(tgedit(fparent).liste.items[s_s^.st.ref_index]).endpos.x),
              minimum(startpos.y, pelement(tgedit(fparent).liste.items[s_s^.st.ref_index]).endpos.y), maximum(startpos.x, pelement(tgedit(fparent).liste.items[s_s^.st.ref_index]).endpos.x),
              maximum(startpos.y, pelement(tgedit(fparent).liste.items[s_s^.st.ref_index]).endpos.y));
          reihe_endp: rechteck := rect(minimum(startpos.x, pvektor_reihe(tgedit(fparent).liste.items[s_s^.st.ref_index]).reihe_endpos.x),
              minimum(startpos.y, pvektor_reihe(tgedit(fparent).liste.items[s_s^.st.ref_index]).reihe_endpos.y), maximum(startpos.x, pvektor_reihe(tgedit(fparent).liste.items[s_s^.st.ref_index]).reihe_endpos.x),
              maximum(startpos.y, pvektor_reihe(tgedit(fparent).liste.items[s_s^.st.ref_index]).reihe_endpos.y));
        end;
        invalidaterect(fparent.handle, @rechteck, True);
      end;
			if e_s.st.typ = referenz then
      begin
        moveTo(dc, endpos.x, endpos.y);
        case e_s.st.ref_punkt of
          startp: rechteck := rect(minimum(startpos.x, pelement(tgedit(fparent).liste.items[e_s^.st.ref_index]).startpos.x),
              minimum(startpos.y, pelement(tgedit(fparent).liste.items[e_s^.st.ref_index]).startpos.y),
              maximum(startpos.x, pelement(tgedit(fparent).liste.items[e_s^.st.ref_index]).startpos.x), maximum(startpos.y, pelement(tgedit(fparent).liste.items[e_s^.st.ref_index]).startpos.y));
          endp: rechteck := rect(minimum(startpos.x, pelement(tgedit(fparent).liste.items[e_s^.st.ref_index]).endpos.x),
              minimum(startpos.y, pelement(tgedit(fparent).liste.items[e_s^.st.ref_index]).endpos.y), maximum(startpos.x, pelement(tgedit(fparent).liste.items[e_s^.st.ref_index]).endpos.x),
              maximum(startpos.y, pelement(tgedit(fparent).liste.items[e_s^.st.ref_index]).endpos.y));
					reihe_endp: rechteck := rect(minimum(startpos.x, pvektor_reihe(tgedit(fparent).liste.items[e_s^.st.ref_index]).reihe_endpos.x),
              minimum(startpos.y, pvektor_reihe(tgedit(fparent).liste.items[e_s^.st.ref_index]).reihe_endpos.y), maximum(startpos.x, pvektor_reihe(tgedit(fparent).liste.items[e_s^.st.ref_index]).reihe_endpos.x),
              maximum(startpos.y, pvektor_reihe(tgedit(fparent).liste.items[e_s^.st.ref_index]).reihe_endpos.y));
        end;
        invalidaterect(fparent.handle, @rechteck, True);
      end;
    end;
end;{Loesche_marken}

function TElement.Punkt_innerhalb(DC: HDC; Punkt: Tpoint): Byte;
var
	recht: Trect;
begin
	punkt_innerhalb := 255;
	rechteck(startpos.x, startpos.y, endpos.x, endpos.y, recht);
	if innerhalb_p(@punkt, @recht) then
	begin
		startp_alt := startpos;
		endp_alt := endpos;
		punkt_innerhalb := 0;
		if not (Markiert) then zeichne_marken(DC);
		markiert := True;
	end;
end;


function TElement.Liegt_innerhalb(DC: HDC; Bereich: TRect): Boolean;
var 
  Elementbereich: TRect;
  liegt_drinn: Boolean;
begin{Liegt_innerhalb}
  liegt_innerhalb := False;
  Rechteck(startpos.x, startpos.y, endpos.x, endpos.y, elementbereich);
  Liegt_drinn := innerhalb_r(@Elementbereich, @bereich);
  if liegt_drinn then
  begin
		startp_alt := startpos;
    endp_alt := endpos;
    markiert := True;
    zeichne_marken(DC);
    liegt_innerhalb := True;
    if (s_s.st.typ = absolut) and not s_s.st.null_noch_setzen and (s_s.st.ref_index = -1) then
    begin
      Rechteck(s_s.st.null.x, s_s.st.null.y, s_s.st.null.x, s_s.st.null.y, elementbereich);
      s_nullpunkt.markiert := innerhalb_r(@Elementbereich, @bereich);
    end
		else s_nullpunkt.markiert := False;
    if (e_s.st.typ = absolut) and not e_s.st.null_noch_setzen and (e_s.st.ref_index = -1) then
    begin
      Rechteck(e_s.st.null.x, e_s.st.null.y, e_s.st.null.x, e_s.st.null.y, elementbereich);
      e_nullpunkt.markiert := innerhalb_r(@Elementbereich, @bereich);
    end
    else e_nullpunkt.markiert := False;
  end
	else
  begin
    s_nullpunkt.markiert := False;
    e_nullpunkt.markiert := False;
  end;
end;{Liegt_innerhalb}

function TElement.In_marke(Punkt: TPoint; var marke: PPoint; var op: TOperation; var Versatz: PPoint): Boolean;
var 
  quadrat: Trect;
begin{in_marke}
  in_marke := False;
  if markiert then
  begin{Pr¸fung}
    markenrechteck(startpos.x, startpos.y, quadrat);{ Rechteck um den Startpunkt erzeugen }
    if innerhalb_p(@Punkt, @quadrat) then
    begin{startpunkt}
			startp_alt := startpos;
      marke := @startpos;
      In_marke := True;
			op := all;
      s_markiert := True;
      e_markiert := False;
      e_nullpunkt.markiert := False;
      if (s_s^.st.typ = absolut) and not s_s^.st.null_noch_setzen and (s_s.st.ref_index = -1) then s_nullpunkt.markiert := True;
    end
    {startpunkt}
    else
    {Pr¸fe Endpunkt}
    begin
      markenrechteck(endpos.x, endpos.y, quadrat);{ Rechteck um den Endpunkt erzeugen }
      if innerhalb_p(@Punkt, @quadrat) then
      begin{endpunkt}
        endp_alt := endpos;
        marke := @endpos;
        In_marke := True;
        op := all;
        s_markiert := False;
        e_markiert := True;
        s_nullpunkt.markiert := False;
        if (e_s^.st.typ = absolut) and not e_s^.st.null_noch_setzen and (e_s.st.ref_index = -1) then e_nullpunkt.markiert := True;
      end{endpunkt}
    end;{Pr¸fe Endpunkt}
  end
  {Pr¸fung}
  else
  begin
    s_nullpunkt.markiert := False;
		e_nullpunkt.markiert := False;
  end;
end;{in_marke}


procedure TElement.Verschiebe(DC: HDC; dx, dy: Integer; var posi_1, posi_2: TPoint);
begin{Verschieben}
  if markiert then
  begin
    loeschen_v(DC);
    startpos.x := startpos.x + dx;
    startpos.y := startpos.y + dy;
    endpos.x := endpos.x + dx;
    endpos.y := endpos.y + dy;
    if s_nullpunkt.markiert then
    begin
      s_s^.st.null.x := s_s^.st.null.x + dx;
      s_s^.st.null.y := s_s^.st.null.y + dy;
    end;
    if e_nullpunkt.markiert then
    begin
      e_s^.st.null.x := e_s^.st.null.x + dx;
      e_s^.st.null.y := e_s^.st.null.y + dy;
    end;
    zeichnen_v(DC);
  end;
end;{Verschieben}

procedure TElement.Verschiebe_cursor(DC: HDC; dx, dy: Integer; var posi_1, posi_2: TPoint; Shift: Boolean);
begin{Verschieben}
	if s_markiert then
	begin
		startpos.x := startpos.x + dx;
		startpos.y := startpos.y + dy;
	end
	else if e_markiert then
	begin
		endpos.x := endpos.x + dx;
		endpos.y := endpos.y + dy;
	end
	else verschiebe(dc, dx, dy, posi_1, posi_2);
end;

procedure Telement.beleg_bereich(var bereich: Trect);
begin
  rechteck(startpos.x, startpos.y, endpos.x, endpos.y, bereich);
end;

function TElement.GetPopupMenu: HMenu;
var 
  Neumenu: HMenu;
begin{GetPopupMenu}
  Neumenu := createpopupmenu;
  insertmenu(Neumenu, 0,mf_bycommand, id_km_NachVorne, {$ifdef fra}'en &avant'
    {$else}{$ifdef usa}'in &front'
    {$else}'Nach &vorne'{$endif}{$endif});
	insertmenu(Neumenu, 0,mf_bycommand, id_km_NachHinten, {$ifdef fra}'en &arriËre'
    {$else}{$ifdef usa}'&behind'
    {$else}'Nach &hinten'{$endif}{$endif});
  insertmenu(Neumenu, 0,mf_bycommand, id_km_eigenschaften, {$ifdef fra}'&CaractÈristiques'
		{$else}{$ifdef usa}'&Attributes'
    {$else}'&Eigenschaften'{$endif}{$endif});


  {%PK: Neuer Men¸punkt}
  InsertMenu(Neumenu, 0,mf_bycommand, id_km_Stempeln, {$ifdef usa}'Tracked'{$else}{$ifdef fra}'&Tamponner'
    {$else}'&Stempeln'{$endif}{$endif});

  if Stempeln then CheckmenuItem(NeuMenu, id_km_Stempeln, mf_checked)
  else CheckMenuItem(NeuMenu, id_km_Stempeln, mf_unchecked);

  {AppendMenu(Neumenu, mf_Popup,LoadMenu(HInstance,makeintresource(id_KontextMenu)),'Hallo');}
  GetPopupMenu := Neumenu;
end;{GetPopupMenu}


function TElement.Eigenschaften(ap: TForm): Boolean;
var
  ergebnis: Longint;
	alt_neu: pelement;
begin{Eigenschaften}
	Pakmaform.AusschneidenFenster := nil;
	if Pakmaform.VerschiebenListe <> nil then Dispose(Pakmaform.VerschiebenListe, Done);
	Pakmaform.VerschiebenListe := nil;
	eigenschaftenform.aufruf := caeigenschaften;
	eigenschaftenform.element := @self;
	eigenschaftenform.ausgabefenster := tgedit(fparent);
	markiert := True;
	ergebnis := eigenschaftenform.showmodal;
	while ergebnis = mrIgnore do
	begin
		alt_neu := tgedit(fparent).neu;
		if pakmaform.sperre_eingaben = seabsnullpunkt then tgedit(fparent).nullpunkt_setzen;
		if pakmaform.sperre_eingaben in [serelnullpunkt, senachlaeufer, seSkalaReferenz] then screen.cursor := crcross;
		repeat
			application.ProcessMessages;
		until ((tgedit(fparent).werkzeug = ed_zeiger) and (pakmaform.sperre_eingaben = seabsnullpunkt)) or ((pakmaform.sperre_eingaben in [serelnullpunkt, senachlaeufer, seSkalaReferenz]) and
			(tgedit(fparent).neu <> NIL) and tgedit(fparent).neu.ist_markiert) or (pakmaform.sperre_eingaben = seAbbruch);
		eigenschaftenform.aufruf := casperre_eingaben;
		if pakmaform.sperre_eingaben in [serelnullpunkt, senachlaeufer, seSkalaReferenz] then
		begin
			eigenschaftenform.verbindung_bezug_index := tgedit(fparent).liste.indexof(tgedit(fparent).neu);
			if tgedit(fparent).neu.s_markiert then eigenschaftenform.verbindung_bezug_punkt := startp;
			if tgedit(fparent).neu.typ = ed_vektor_reihe then
			begin
				if tgedit(fparent).neu.e_markiert then eigenschaftenform.verbindung_bezug_punkt := reihe_endp;
				if pvektor_Reihe(tgedit(fparent).neu).es_markiert then eigenschaftenform.verbindung_bezug_punkt := endp;
			end
			else
			begin
				if tgedit(fparent).neu.e_markiert then eigenschaftenform.verbindung_bezug_punkt := endp;
			end;
			tgedit(fparent).Loesche_markierungen;
			tgedit(fparent).neu := alt_neu;
		end;
		if pakmaform.sperre_eingaben = seAbbruch then
		begin
			tgedit(fparent).Loesche_markierungen;
			markiert := True;
			tgedit(fparent).neu := alt_neu;
		end;
    ergebnis := eigenschaftenform.showmodal;
  end;
  eigenschaften := ergebnis = mrOk;
end;{Eigenschaften}

procedure TElement.AusgabeInit;
begin{AusgabeInit}
	sichtbar := True;
	l_farbe_alt := l_farbe;
	f_farbe_alt := f_farbe;
	startp_alt := startpos;
	endp_alt := endpos;
end;{AusgabeInit}

procedure TElement.ResetPosition;
begin{ResetPosition}
	sichtbar := True;
	l_farbe := l_farbe_alt;
	f_farbe := f_farbe_alt;
	startpos := startp_alt;
	endpos := endp_alt;
end;{ResetPosition}

procedure TElement.ResetLoaded;
begin
end;

{%PK2: neu um Zeigerinit auf Reihenelemente vererben zu kˆnnen, objektorientierter Stil}
procedure TElement.Zeigerinit;
begin
  s_s^.zeigerinit;
  e_s^.zeigerinit;
end;


{%PK Die foglenden _Rountinen sind aus Pakout ausgelagert und ins TElement gebracht,
wo sie auch hingehˆren, sonst gibt es bei jeder weiteren ƒnderung an den Elementen
immer wieder Schwierigkeiten. (objektorientierter Stil)}
procedure TElement.Element_Kopieren(var Elem: PElement);
begin
  if not (Elem = NIL) then
  begin
    Elem^.fparent := fparent;
    Elem^.startpos := startpos;
		Elem^.endpos := endpos;
    Elem^.startp_alt := startp_alt;
    Elem^.endp_alt := endp_alt;
    Elem^.puffer_start := puffer_start;
    Elem^.puffer_end := puffer_end;
    Elem^.l_farbe := l_farbe;
    Elem^.f_farbe := f_farbe;
		Elem^.l_breite := l_breite;
    Elem^.radius := radius;

    elem^.liniendicke := liniendicke;{&SB102: neu}
    elem^.linienmuster := linienmuster;

    Elem^.Typ := Typ;{TEd_Werkzeug also Elementtyp wird ¸bergeben}

    elem^.Name := pakmaform.getNewElementName(elem);

    Elem^.markiert := True;
    Elem^.s_markiert := False;
    Elem^.e_markiert := False;
    Elem^.l_breite := l_breite;
    Elem^.polar := polar;
		Elem^.stempeln := stempeln;
    elem.s_nullpunkt.markiert := False;
    elem.e_nullpunkt.markiert := False;
    elem.in_hintergrund_zeichnen := in_hintergrund_zeichnen;
		elem.AltIndex := AltIndex;
		elem.AltName := AltName;
		if True{s_s^.st.typ in [absolut,relativ]} then Elem^.s_s^.st := s_s^.st
		else
    begin
      Elem^.s_s^.st.typ := fixiert;
      Elem^.s_s^.st.xbez := s_s^.st.xbez;
      Elem^.s_s^.st.ybez := s_s^.st.ybez;
      Elem^.s_s^.st.f_x := s_s^.st.f_x;
			Elem^.s_s^.st.f_y := s_s^.st.f_y;
			Elem^.s_s^.st.f_xb := s_s^.st.f_xb;
			Elem^.s_s^.st.f_yb := s_s^.st.f_yb;
      elem^.s_s^.st.ref_index := s_s^.st.ref_index;
      elem^.s_s^.st.ref_punkt := s_s^.st.ref_punkt;
      elem^.s_s^.st.null_noch_setzen := s_s^.st.null_noch_setzen;
			elem^.s_s^.st.ref_pol := s_s^.st.ref_pol;
    end;
		if True{e_s^.st.typ in [absolut,relativ]} then Elem^.e_s^.st := e_s^.st
    else
    begin
      Elem^.e_s^.st.typ := fixiert;
      Elem^.e_s^.st.xbez := e_s^.st.xbez;
      Elem^.e_s^.st.ybez := e_s^.st.ybez;
      Elem^.e_s^.st.f_x := e_s^.st.f_x;
			Elem^.e_s^.st.f_y := e_s^.st.f_y;
			Elem^.e_s^.st.f_xb := e_s^.st.f_xb;
			Elem^.e_s^.st.f_yb := e_s^.st.f_yb;
			elem^.e_s^.st.ref_index := e_s^.st.ref_index;
			elem^.e_s^.st.ref_punkt := e_s^.st.ref_punkt;
			elem^.e_s^.st.null_noch_setzen := e_s^.st.null_noch_setzen;
			elem^.e_s^.st.ref_pol := e_s^.st.ref_pol;
		end;
	end;
	Elem.Ebene := TGEdit(Elem.FParent).AktiveEbene;
	Elem.s_s.PhiNull := s_s.PhiNull;
	Elem.s_s.AltRefName := s_s.AltRefName;
	Elem.s_s.AltXFensterName := s_s.AltXFensterName;
	Elem.s_s.AltYFensterName := s_s.AltYFensterName;
	Elem.e_s.AltRefName := e_s.AltRefName;
	Elem.e_s.AltXFensterName := e_s.AltXFensterName;
	Elem.e_s.AltYFensterName := e_s.AltYFensterName;
end;

procedure TElement.Pruefe_Aenderung(ausschneid_index, anz: Integer);
begin{PruefeAenderung}
	if (s_s^.st.typ = referenz) or ((s_s^.st.typ = absolut) and not s_s^.st.null_noch_setzen and (s_s^.st.ref_index <> -1)) then if (s_s^.st.ref_index = ausschneid_index) then s_s^.st.ref_index := anz;
//		else if (s_s^.st.ref_index > ausschneid_index) then s_s^.st.ref_index := s_s^.st.ref_index - 1;

	if (e_s^.st.typ = referenz) or ((e_s^.st.typ = absolut) and not e_s^.st.null_noch_setzen and (e_s^.st.ref_index <> -1)) then if (e_s^.st.ref_index = ausschneid_index) then e_s^.st.ref_index := anz;
//		else if (e_s^.st.ref_index > ausschneid_index) then e_s^.st.ref_index := e_s^.st.ref_index - 1;

	if (s_s^.st.typ = absolut) and (s_s^.st.xskaltyp in [Graph, Balken]) then if (s_s^.st.xfenster = ausschneid_index) then s_s^.st.xfenster := anz;
//		else if (s_s^.st.xfenster > ausschneid_index) then s_s^.st.xfenster := s_s^.st.xfenster - 1;

	if (e_s^.st.typ = absolut) and (e_s^.st.xskaltyp in [Graph, Balken]) then if (e_s^.st.xfenster = ausschneid_index) then e_s^.st.xfenster := anz;
//		else if (e_s^.st.xfenster > ausschneid_index) then e_s^.st.xfenster := e_s^.st.xfenster - 1;

	if (s_s^.st.typ = absolut) and (s_s^.st.yskaltyp in [Graph, Balken]) then if (s_s^.st.yfenster = ausschneid_index) then s_s^.st.yfenster := anz;
//		else if (s_s^.st.yfenster > ausschneid_index) then s_s^.st.yfenster := s_s^.st.yfenster - 1;

	if (e_s^.st.typ = absolut) and (e_s^.st.yskaltyp in [Graph, Balken]) then if (e_s^.st.yfenster = ausschneid_index) then e_s^.st.yfenster := anz;
//		else if (e_s^.st.yfenster > ausschneid_index) then e_s^.st.yfenster := e_s^.st.yfenster - 1;

{          IF (s_s^.st.typ = referenz) and
				 (s_s^.st.ref_index > ausschneid_index)
			THEN s_s^.st.ref_index := s_s^.st.ref_index-1
			ELSE
			IF (s_s^.st.typ = referenz) and
				 (s_s^.st.ref_index = ausschneid_index)
			THEN s_s^.st.ref_index := anz;


			IF (e_s^.st.typ = referenz) and
				 (e_s^.st.ref_index > ausschneid_index)
			THEN e_s^.st.ref_index := e_s^.st.ref_index-1
			ELSE
			IF (e_s^.st.typ = referenz) and
				 (e_s^.st.ref_index = ausschneid_index)
			THEN e_s^.st.ref_index := anz;}
end;{PruefeAenderung}

procedure TElement.Pruefe_Aenderung_nh(ausschneid_index, anz: Integer);
begin{PruefeAenderung}
	if (s_s^.st.typ = referenz) or ((s_s^.st.typ = absolut) and not s_s^.st.null_noch_setzen and (s_s^.st.ref_index <> -1)) then if (s_s^.st.ref_index = ausschneid_index) then s_s^.st.ref_index := anz;
//    else if (s_s^.st.ref_index < ausschneid_index) then s_s^.st.ref_index := s_s^.st.ref_index + 1;

	if (e_s^.st.typ = referenz) or ((e_s^.st.typ = absolut) and not e_s^.st.null_noch_setzen and (e_s^.st.ref_index <> -1)) then if (e_s^.st.ref_index = ausschneid_index) then e_s^.st.ref_index := anz;
//    else if (e_s^.st.ref_index < ausschneid_index) then e_s^.st.ref_index := e_s^.st.ref_index + 1;


	if (s_s^.st.typ = absolut) and (s_s^.st.xskaltyp in [Graph, Balken]) then if (s_s^.st.xfenster = ausschneid_index) then s_s^.st.xfenster := anz;
//    else if (s_s^.st.xfenster < ausschneid_index) then s_s^.st.xfenster := s_s^.st.xfenster + 1;

	if (e_s^.st.typ = absolut) and (e_s^.st.xskaltyp in [Graph, Balken]) then if (e_s^.st.xfenster = ausschneid_index) then e_s^.st.xfenster := anz;
//    else if (e_s^.st.xfenster < ausschneid_index) then e_s^.st.xfenster := e_s^.st.xfenster + 1;

	if (s_s^.st.typ = absolut) and (s_s^.st.yskaltyp in [Graph, Balken]) then if (s_s^.st.yfenster = ausschneid_index) then s_s^.st.yfenster := anz;
//    else if (s_s^.st.yfenster < ausschneid_index) then s_s^.st.yfenster := s_s^.st.yfenster + 1;

	if (e_s^.st.typ = absolut) and (e_s^.st.yskaltyp in [Graph, Balken]) then if (e_s^.st.yfenster = ausschneid_index) then e_s^.st.yfenster := anz;
//		else if (e_s^.st.yfenster < ausschneid_index) then e_s^.st.yfenster := e_s^.st.yfenster + 1;

{      IF (s_s^.st.typ = referenz) and
				 (s_s^.st.ref_index < ausschneid_index)
			THEN s_s^.st.ref_index := s_s^.st.ref_index+1
			ELSE
			IF (s_s^.st.typ = referenz) and
				 (s_s^.st.ref_index = ausschneid_index)
			THEN s_s^.st.ref_index := anz;


			IF (e_s^.st.typ = referenz) and
				 (e_s^.st.ref_index < ausschneid_index)
			THEN e_s^.st.ref_index := e_s^.st.ref_index+1
			ELSE
			IF (e_s^.st.typ = referenz) and
				 (e_s^.st.ref_index = ausschneid_index)
      THEN e_s^.st.ref_index := anz;}
end;{PruefeAenderung}

procedure TElement.verschiebe_in_liste(anzahl: Integer);
begin
  if (s_s^.st.typ = referenz) and
    (s_s^.st.ref_index < anzahl) then s_s^.st.ref_index := s_s^.st.ref_index + 1;
  if (e_s^.st.typ = referenz) and
    (e_s^.st.ref_index < anzahl) then e_s^.st.ref_index := e_s^.st.ref_index + 1;
end;

procedure TElement.Element_kopie_1(ausschneid: Integer; var save_index_s, save_index_e, save_index_es: Integer);
begin
  if (s_s^.st.typ = referenz) and
		(s_s^.st.ref_index > ausschneid) then save_index_s := s_s^.st.ref_index - 1;

  if (e_s^.st.typ = referenz) and
    (e_s^.st.ref_index > ausschneid) then save_index_e := e_s^.st.ref_index - 1;
end;

procedure Telement.Element_kopie_2(var save_index_s, save_index_e, save_index_es: Integer);
begin
  if save_index_s <> -1 then s_s^.st.ref_index := save_index_s;
  if save_index_e <> -1 then e_s^.st.ref_index := save_index_e;
end;

procedure TElement.Element_kopie_3(ausschneid: Integer; var save_index_s, save_index_e, save_index_es: Integer);
begin
  if (s_s^.st.typ = referenz) and
    (s_s^.st.ref_index < ausschneid) then save_index_s := s_s^.st.ref_index + 1;

  if (e_s^.st.typ = referenz) and
    (e_s^.st.ref_index < ausschneid) then save_index_e := e_s^.st.ref_index + 1;
end;

procedure TElement.verschiebe_in_liste_2;
begin
  if (s_s^.st.typ = referenz) and
    (s_s^.st.ref_index > 0) then s_s^.st.ref_index := s_s^.st.ref_index + 1;
  if (e_s^.st.typ = referenz) and
    (e_s^.st.ref_index > 0) then e_s^.st.ref_index := e_s^.st.ref_index + 1;
end;{verschiebe_in_Liste_2}

procedure TElement.verbindung_fixiert;
begin
  if s_markiert then s_s^.st.typ := fixiert
  else e_s^.st.typ := fixiert;
end;

procedure TElement.setze_fixiert;
begin
  if s_s^.st.typ = referenz then s_s^.st.typ := fixiert;
  if e_s^.st.typ = referenz then e_s^.st.typ := fixiert;
end;

procedure TElement.verbindung_relativ_set(inhalt: PEigenschaften);
begin{TElement.verbindung_relativ_set}
  if s_markiert then
  begin
    if s_s^.st.typ = relativ then
    begin
      inhalt^.xbez := s_s^.st.xbez;
      inhalt^.ybez := s_s^.st.ybez;
      inhalt^.xfaktor := s_s^.st.f_x;
      inhalt^.yfaktor := s_s^.st.f_y;
    end;
  end
  else
  begin
    if e_s^.st.typ = relativ then
    begin
      inhalt^.xbez := e_s^.st.xbez;
      inhalt^.ybez := e_s^.st.ybez;
      inhalt^.xfaktor := e_s^.st.f_x;
      inhalt^.yfaktor := e_s^.st.f_y;
    end;
  end;
end;{TElement.verbindung_relativ_set}

procedure TElement.verbindung_relativ_get(inhalt: PEigenschaften);
begin{TElement.verbindung_relativ_get}
  if s_markiert then
  begin
    s_s^.st.xbez := inhalt^.xbez;
    s_s^.st.ybez := inhalt^.ybez;
    s_s^.st.f_x := inhalt^.xfaktor;
    s_s^.st.f_y := inhalt^.yfaktor;
    s_s^.st.typ := relativ;
  end
  else
  begin
    e_s^.st.xbez := inhalt^.xbez;
    e_s^.st.ybez := inhalt^.ybez;
    e_s^.st.f_x := inhalt^.xfaktor;
    e_s^.st.f_y := inhalt^.yfaktor;
    e_s^.st.typ := relativ;
  end;
end;{TElement.verbindung_relativ_get}

procedure TElement.verbindung_absolut_set(inhalt: PEigenschaften);
begin{TElement.verbindung_absolut_set}
  if s_markiert then
  begin
    if s_s^.st.typ = absolut then
    begin
      inhalt^.xbez := s_s^.st.xbez;
      inhalt^.ybez := s_s^.st.ybez;
      inhalt^.xfaktor := s_s^.st.f_x;
      inhalt^.yfaktor := s_s^.st.f_y;

      inhalt^.xskal := s_s^.st.xskal;
      inhalt^.xskaltyp := s_s^.st.xskaltyp;
      inhalt^.xgraphbez_x := s_s^.st.xgraphbez_x;
      inhalt^.xgraphbez_y := s_s^.st.xgraphbez_y;

      inhalt^.yskal := s_s^.st.yskal;
      inhalt^.yskaltyp := s_s^.st.yskaltyp;
      inhalt^.ygraphbez_x := s_s^.st.ygraphbez_x;
      inhalt^.ygraphbez_y := s_s^.st.ygraphbez_y;
    end;
  end
  else if e_markiert then
  begin
    if e_s^.st.typ = absolut then
    begin
      inhalt^.xbez := e_s^.st.xbez;
      inhalt^.ybez := e_s^.st.ybez;
      inhalt^.xfaktor := e_s^.st.f_x;
      inhalt^.yfaktor := e_s^.st.f_y;

      inhalt^.xskal := e_s^.st.xskal;
      inhalt^.xskaltyp := e_s^.st.xskaltyp;
      inhalt^.xgraphbez_x := e_s^.st.xgraphbez_x;
      inhalt^.xgraphbez_y := e_s^.st.xgraphbez_y;

      inhalt^.yskal := e_s^.st.yskal;
      inhalt^.yskaltyp := e_s^.st.yskaltyp;
      inhalt^.ygraphbez_x := e_s^.st.ygraphbez_x;
      inhalt^.ygraphbez_y := e_s^.st.ygraphbez_y;
    end;
  end;
end;{TElement.verbindung_absolut_set}

procedure TElement.verbindung_absolut_get(inhalt: PEigenschaften; var ppos: PPosition);
begin{TElement.verbindung_absolut_get}
  if s_markiert then ppos := s_s
  else if e_markiert then ppos := e_s
  else ppos := NIL;
end;{TElement.verbindung_absolut_get}

procedure TElement.Verbindung_mitbewegen;
begin
  if s_markiert then s_s^.st.typ := mitbewegen
  else e_s^.st.typ := mitbewegen;
end;

procedure TElement.verbindung_referenz(bezug_index: Integer; bezug_punkt: TVerb_punkt);
begin
  if s_markiert then
  begin
    s_s^.st.typ := referenz;
    s_s^.st.ref_index := bezug_index;
    s_s^.st.ref_punkt := bezug_punkt;
  end
  else if e_markiert then
  begin
    e_s^.st.typ := referenz;
    e_s^.st.ref_index := bezug_index;
    e_s^.st.ref_punkt := bezug_punkt;
  end;
end;

procedure TElement.verbindung_bezug(var bezug_punkt: TVerb_punkt);
begin
  if e_markiert then bezug_punkt := endp
  else bezug_punkt := startp;
end;

procedure TElement.Nullpunkt_ist_gewaehlt(position_1, position_2: TPoint);
begin
  s_nullpunkt.markiert := False;
  e_nullpunkt.markiert := False;
  if s_markiert then
  begin
    s_s^.st.null := l2s(position_1);
    s_s^.st.null_noch_setzen := False;
    s_s^.st.ref_index := -1;
    //		s_nullpunkt.markiert:=true;
  end
  else
  begin
    e_s^.st.null := l2s(position_2);
    e_s^.st.null_noch_setzen := False;
		e_s^.st.ref_index := -1;
		//		e_nullpunkt.markiert:=true;
	end;
end;

procedure TElement.setze_relativen_nullpunkt(bezug_index: Integer; bezug_punkt: TVerb_punkt);
begin
	if s_markiert then
	begin
		s_s^.st.null_noch_setzen := False;
		s_s^.st.ref_index := bezug_index;
		s_s^.st.ref_punkt := bezug_punkt;
		if pelement(tgedit(fparent).liste.items[bezug_index]).typ = ed_graph then
		begin
			s_s.st.null := l2s(pgrafenfenster(tgedit(fparent).liste.items[bezug_index]).graf_data[maximum(1,minimum(max, Integer(bezug_punkt)))].ursprung);
		end
		else case bezug_punkt of
				startp: s_s^.st.null := l2s(pelement(tgedit(fparent).liste.items[bezug_index]).startpos);
				endp: s_s^.st.null := l2s(pelement(tgedit(fparent).liste.items[bezug_index]).endpos);
				reihe_endp: s_s^.st.null := l2s(pvektor_reihe(tgedit(fparent).liste.items[bezug_index]).reihe_endpos);
			end;
	end
	else if e_markiert then
	begin
		e_s^.st.null_noch_setzen := False;
		e_s^.st.ref_index := bezug_index;
		e_s^.st.ref_punkt := bezug_punkt;
		if pelement(tgedit(fparent).liste.items[bezug_index]).typ = ed_graph then
		begin
			e_s.st.null := l2s(pgrafenfenster(tgedit(fparent).liste.items[bezug_index]).graf_data[maximum(1,minimum(max, Integer(bezug_punkt)))].ursprung);
		end
		else case bezug_punkt of
				startp: e_s^.st.null := l2s(pelement(tgedit(fparent).liste.items[bezug_index]).startpos);
				endp: e_s^.st.null := l2s(pelement(tgedit(fparent).liste.items[bezug_index]).endpos);
				reihe_endp: e_s^.st.null := l2s(pvektor_reihe(tgedit(fparent).liste.items[bezug_index]).reihe_endpos);
			end;
	end;
	setze_referenz(tgedit(fparent).liste);
end;

procedure TElement.Pruefe_Aenderung_2(ausschneid_index: Integer);
begin{TElement.Pruefe_Aenderung_2}
  if ((s_s^.st.typ = referenz) or ((s_s^.st.typ = absolut) and not s_s^.st.null_noch_setzen and (s_s^.st.ref_index <> -1))) and
    (s_s^.st.ref_index = ausschneid_index) then
  begin
    s_s^.st.typ := fixiert;
    s_s^.st.null_noch_setzen := True;
  end;
  if ((e_s^.st.typ = referenz) or ((e_s^.st.typ = absolut) and not e_s^.st.null_noch_setzen and (e_s^.st.ref_index <> -1))) and
    (e_s^.st.ref_index = ausschneid_index) then
  begin
    e_s^.st.typ := fixiert;
    e_s^.st.null_noch_setzen := True;
  end;

  if ((s_s^.st.typ = referenz) or ((s_s^.st.typ = absolut) and not s_s^.st.null_noch_setzen and (s_s^.st.ref_index <> -1))) and
    (s_s^.st.ref_index > ausschneid_index) then s_s^.st.ref_index := s_s^.st.ref_index - 1;
  if ((e_s^.st.typ = referenz) or ((e_s^.st.typ = absolut) and not e_s^.st.null_noch_setzen and (e_s^.st.ref_index <> -1))) and
    (e_s^.st.ref_index > ausschneid_index) then e_s^.st.ref_index := e_s^.st.ref_index - 1;


  if (s_s^.st.typ = absolut) then
  begin
    if (s_s^.st.xskaltyp in [Graph, Balken]) then if s_s^.st.xfenster = ausschneid_index then
      begin
        s_s^.st.typ := fixiert;
        s_s^.st.xskaltyp := nicht;
        s_s^.st.yskaltyp := nicht;
      end
      else if s_s^.st.xfenster > ausschneid_index then s_s^.st.xfenster := s_s^.st.xfenster - 1;
    if (s_s^.st.yskaltyp in [Graph, Balken]) then if s_s^.st.yfenster = ausschneid_index then
      begin
        s_s^.st.typ := fixiert;
        s_s^.st.xskaltyp := nicht;
        s_s^.st.yskaltyp := nicht;
      end
      else if s_s^.st.yfenster > ausschneid_index then s_s^.st.yfenster := s_s^.st.yfenster - 1;
  end;

  if (e_s^.st.typ = absolut) then
  begin
    if (e_s^.st.xskaltyp in [Graph, Balken]) then if e_s^.st.xfenster = ausschneid_index then
      begin
        e_s^.st.typ := fixiert;
        e_s^.st.xskaltyp := nicht;
        e_s^.st.yskaltyp := nicht;
      end
      else if e_s^.st.xfenster > ausschneid_index then e_s^.st.xfenster := e_s^.st.xfenster - 1;
    if (e_s^.st.yskaltyp in [Graph, Balken]) then if e_s^.st.yfenster = ausschneid_index then
      begin
        e_s^.st.typ := fixiert;
        e_s^.st.xskaltyp := nicht;
        e_s^.st.yskaltyp := nicht;
      end
      else if e_s^.st.yfenster > ausschneid_index then e_s^.st.yfenster := e_s^.st.yfenster - 1;
  end;

{        IF (s_s^.st.xfenster = ausschneid_index)
					 then s_s^.st.xfenster := anz
				else if (s_s^.st.xfenster > ausschneid_index)
					 THEN s_s^.st.xfenster := s_s^.st.xfenster-1;

			IF (e_s^.st.typ = absolut) and (e_s^.st.yskaltyp in [Graph,Balken]) then
        IF (e_s^.st.xfenster = ausschneid_index)
					 then e_s^.st.xfenster := anz
        else if (e_s^.st.xfenster > ausschneid_index)
           THEN e_s^.st.xfenster := e_s^.st.xfenster-1;}
end;{TElement.Pruefe_Aenderung_2}

procedure TElement.Zeichne_Verbindung(DC: HDC; liste: pcollectionx);
var 
  x1, y1, x2, y2: Integer;
  bezug: PElement;
  bezugpos: TPoint;
begin
  {Erst Startposition:}
  if s_s^.st.typ = referenz then
  begin
    x1 := startpos.x;
    y1 := startpos.y;
    bezug := pelement(liste^.items^[s_s^.st.ref_index]);
    bezug^.get_bezugpos(bezugpos, s_s^.st.ref_punkt);
    x2 := bezugpos.x;
    y2 := bezugpos.y;
    Moveto(DC, x1, y1);
    lineto(DC, x2, y2);
  end;
  {Jetzt Endpos:}
  if e_s^.st.typ = referenz then
  begin
    x1 := endpos.x;
    y1 := endpos.y;
    bezug := pelement(liste^.items^[e_s^.st.ref_index]);
    bezug^.get_bezugpos(bezugpos, e_s^.st.ref_punkt);
    x2 := bezugpos.x;
    y2 := bezugpos.y;
    Moveto(DC, x1, y1);
    lineto(DC, x2, y2);
  end;
end;

procedure TElement.zeichne_nullpunkt(dc: hdc; welche_zeichnen: tnullpunkt_markierte);
var 
  stift, altstift: Hpen;
begin
  if not (tgedit(fparent).werkzeug in [ed_ziehen..ed_ziehen_alu, ed_verschieben]) then
  begin
    if pakmaform.global_zwischenspeichern then
    begin
      tgedit(fparent).animations_canvas.pen.Width := 1;
      tgedit(fparent).animations_canvas.pen.style := psdot;
      if ((welche_zeichnen = markierte) and s_markiert) or (welche_zeichnen in [alle, nur_s]) then if (s_s^.st.typ = absolut) and not s_s^.st.null_noch_setzen then
        begin
          if s_s.st.ref_index = -1 then
          begin
            tgedit(fparent).animations_canvas.pen.color := clblue;
          end
          else tgedit(fparent).animations_canvas.pen.color := cllime;
          tgedit(fparent).animations_canvas.moveTo(startpos.x, startpos.y);
          tgedit(fparent).animations_canvas.lineTo(s_s^.st.null.x, s_s^.st.null.y);
          if s_s.st.ref_index = -1 then tgedit(fparent).animations_canvas.draw(s_s^.st.null.x - 2,s_s^.st.null.y - 2,abs_nullpunkt_bmp)
          else tgedit(fparent).animations_canvas.draw(s_s^.st.null.x - 2,s_s^.st.null.y - 2,
              rel_nullpunkt_bmp);
        end;
      if ((welche_zeichnen = markierte) and e_markiert) or (welche_zeichnen in [alle, nur_e]) then if (e_s^.st.typ = absolut) and not e_s^.st.null_noch_setzen then
        begin
          if e_s.st.ref_index = -1 then
          begin
            tgedit(fparent).animations_canvas.pen.color := clblue;
          end
          else tgedit(fparent).animations_canvas.pen.color := cllime;
          tgedit(fparent).animations_canvas.moveTo(endpos.x, endpos.y);
          tgedit(fparent).animations_canvas.lineTo(e_s^.st.null.x, e_s^.st.null.y);
          if e_s.st.ref_index = -1 then tgedit(fparent).animations_canvas.draw(e_s^.st.null.x - 2,e_s^.st.null.y - 2,abs_nullpunkt_bmp)
          else tgedit(fparent).animations_canvas.draw(e_s^.st.null.x - 2,e_s^.st.null.y - 2,
              rel_nullpunkt_bmp);
        end;
      tgedit(fparent).animations_canvas.pen.Width := tgedit(fparent).liniendicke;
      tgedit(fparent).animations_canvas.pen.style := tpenstyle(tgedit(fparent).linienmuster);
      tgedit(fparent).animations_canvas.pen.color := tgedit(fparent).linienfarbe;
    end
    else
    begin
      if ((welche_zeichnen = markierte) and s_markiert) or (welche_zeichnen in [alle, nur_s]) then if (s_s^.st.typ = absolut) and not s_s^.st.null_noch_setzen then
        begin
          if s_s.st.ref_index = -1 then
          begin
            stift := createpen(ps_dot, 1,rgb(0,0,255));
            altstift := selectobject(DC, stift);
          end
          else
          begin
            stift := createpen(ps_dot, 1,rgb(0,255,0));
            altstift := selectobject(DC, stift);
          end;
          moveTo(dc, startpos.x, startpos.y);
          lineTo(dc, s_s^.st.null.x, s_s^.st.null.y);
          if s_s.st.ref_index = -1 then zeichne_bitmap_transparent(dc, s_s^.st.null.x - 2,s_s^.st.null.y - 2,abs_nullpunkt_bmp, clwhite)
          else zeichne_bitmap_transparent(dc, s_s^.st.null.x - 2,s_s^.st.null.y - 2,
              rel_nullpunkt_bmp, clwhite);
          selectobject(DC, altstift);
          deleteobject(stift);
        end;
      if ((welche_zeichnen = markierte) and e_markiert) or (welche_zeichnen in [alle, nur_e]) then if (e_s^.st.typ = absolut) and not e_s^.st.null_noch_setzen then
				begin
					if e_s.st.ref_index = -1 then
					begin
						stift := createpen(ps_dot, 1,rgb(0,0,255));
						altstift := selectobject(DC, stift);
					end
					else
					begin
						stift := createpen(ps_dot, 1,rgb(0,255,0));
						altstift := selectobject(DC, stift);
					end;
					moveTo(dc, endpos.x, endpos.y);
					lineTo(dc, e_s^.st.null.x, e_s^.st.null.y);
					if e_s.st.ref_index = -1 then zeichne_bitmap_transparent(dc, e_s^.st.null.x - 2,e_s^.st.null.y - 2,abs_nullpunkt_bmp, clwhite)
					else zeichne_bitmap_transparent(dc, e_s^.st.null.x - 2,e_s^.st.null.y - 2,
							rel_nullpunkt_bmp, clwhite);
					selectobject(DC, altstift);
					deleteobject(stift);
				end;
		end;
	end;
end;

procedure TElement.zeichne_nachlaeufer(dc: hdc);
var
	stift, altstift: Hpen;
begin
	if not (tgedit(fparent).werkzeug in [ed_ziehen..ed_ziehen_alu, ed_verschieben]) then if pakmaform.global_zwischenspeichern then
		begin
			tgedit(fparent).animations_canvas.pen.Width := 1;
			tgedit(fparent).animations_canvas.pen.style := psdot;
			tgedit(fparent).animations_canvas.pen.color := clred;
			if s_markiert and (s_s.st.typ = referenz) then
			begin
				tgedit(fparent).animations_canvas.moveTo(startpos.x, startpos.y);
				case s_s.st.ref_punkt of
					startp: tgedit(fparent).animations_canvas.lineTo(pelement(tgedit(fparent).liste.items[s_s^.st.ref_index]).startpos.x, pelement(tgedit(fparent).liste.items[s_s^.st.ref_index]).startpos.y);
					endp: tgedit(fparent).animations_canvas.lineTo(pelement(tgedit(fparent).liste.items[s_s^.st.ref_index]).endpos.x, pelement(tgedit(fparent).liste.items[s_s^.st.ref_index]).endpos.y);
					reihe_endp: tgedit(fparent).animations_canvas.lineTo(pvektor_reihe(tgedit(fparent).liste.items[s_s^.st.ref_index]).reihe_endpos.x,
							pvektor_reihe(tgedit(fparent).liste.items[s_s^.st.ref_index]).reihe_endpos.y);
				end;
			end;
			if e_markiert and (e_s.st.typ = referenz) then
			begin
				tgedit(fparent).animations_canvas.moveTo(endpos.x, endpos.y);
				case e_s.st.ref_punkt of
					startp: tgedit(fparent).animations_canvas.lineTo(pelement(tgedit(fparent).liste.items[e_s^.st.ref_index]).startpos.x, pelement(tgedit(fparent).liste.items[e_s^.st.ref_index]).startpos.y);
					endp: tgedit(fparent).animations_canvas.lineTo(pelement(tgedit(fparent).liste.items[e_s^.st.ref_index]).endpos.x, pelement(tgedit(fparent).liste.items[e_s^.st.ref_index]).endpos.y);
					reihe_endp: tgedit(fparent).animations_canvas.lineTo(pvektor_reihe(tgedit(fparent).liste.items[e_s^.st.ref_index]).reihe_endpos.x,
						pvektor_reihe(tgedit(fparent).liste.items[e_s^.st.ref_index]).reihe_endpos.y);
				end;
			end;
		end
		else
		begin
			stift := createpen(ps_dot, 1,rgb(255,0,0));
			altstift := selectobject(DC, stift);
			if s_markiert and (s_s.st.typ = referenz) then
			begin
				moveTo(dc, startpos.x, startpos.y);
				case s_s.st.ref_punkt of
					startp: lineTo(dc, pelement(tgedit(fparent).liste.items[s_s^.st.ref_index]).startpos.x, pelement(tgedit(fparent).liste.items[s_s^.st.ref_index]).startpos.y);
					endp: lineTo(dc, pelement(tgedit(fparent).liste.items[s_s^.st.ref_index]).endpos.x, pelement(tgedit(fparent).liste.items[s_s^.st.ref_index]).endpos.y);
          reihe_endp: lineTo(dc, pvektor_reihe(tgedit(fparent).liste.items[s_s^.st.ref_index]).reihe_endpos.x, pvektor_reihe(tgedit(fparent).liste.items[s_s^.st.ref_index]).reihe_endpos.y);
        end;
      end;
      if e_markiert and (e_s.st.typ = referenz) then
      begin
        moveTo(dc, endpos.x, endpos.y);
        case e_s.st.ref_punkt of
          startp: lineTo(dc, pelement(tgedit(fparent).liste.items[e_s^.st.ref_index]).startpos.x, pelement(tgedit(fparent).liste.items[e_s^.st.ref_index]).startpos.y);
          endp: lineTo(dc, pelement(tgedit(fparent).liste.items[e_s^.st.ref_index]).endpos.x, pelement(tgedit(fparent).liste.items[e_s^.st.ref_index]).endpos.y);
          reihe_endp: lineTo(dc, pvektor_reihe(tgedit(fparent).liste.items[e_s^.st.ref_index]).reihe_endpos.x, pvektor_reihe(tgedit(fparent).liste.items[e_s^.st.ref_index]).reihe_endpos.y);
        end;
			end;
			selectobject(DC, altstift);
			deleteobject(stift);
		end;
end;

procedure TElement.zeichne_elementname(dc: hdc);
var
	Text: array[0..255] of Char;
begin
	if not (tgedit(fparent).werkzeug in [ed_einfuegen, ed_ziehen..ed_ziehen_alu, ed_verschieben]) or (Pakmaform.Sperre_Eingaben in [seNachlaeufer, seRelNullpunkt]) then
	begin
		strpcopy(Text, Name);
		zeichne_outlinedtext_pt(DC, point(startpos.x + (endpos.x - startpos.x)div 2, minimum(startpos.y, endpos.y) - 15), Text, pakmaform.elementnamen_farbe, clblack, 15, ta_center, True);
	end;
end;

procedure TElement.get_bezugpos(var bezugpos: TPoint; ref_punkt: TVerb_punkt);
begin
	if ref_punkt = startp then bezugpos := startpos
	else if ref_punkt = endp then bezugpos := endpos;
end;

procedure TElement.setze_referenz(liste: pcollectionx);
var
	ziel: Pelement;
	vpos: PPoint;
begin{setze_referenz}
	if (s_s^.st.typ = referenz) or ((s_s^.st.typ = absolut) and not s_s^.st.null_noch_setzen and (s_s^.st.ref_index <> -1)) then
	begin{startpunkt referenziert}
		ziel := pelement(liste^.items^[s_s^.st.ref_index]);
		ziel^.setze_referenz_2(s_s^.st.ref_punkt, vpos);
		begin{Referenz auf punkt von ziel}
			s_s^.st.ref_dx := startpos.x - vpos^.x;
			s_s^.st.ref_dy := startpos.y - vpos^.y;
			s_s^.st.zeiger_ref := vpos;
		end{referenz auf punkt von ziel}
	end;{startpunkt referenziert}

	if (e_s^.st.typ = referenz) or ((e_s^.st.typ = absolut) and not e_s^.st.null_noch_setzen and (e_s^.st.ref_index <> -1)) then
	begin{endpunkt referenziert}
		ziel := pelement(liste^.items^[e_s^.st.ref_index]);
		ziel^.setze_referenz_2(e_s^.st.ref_punkt, vpos);
		begin{Referenz auf punkt von ziel}
			e_s^.st.ref_dx := endpos.x - vpos^.x;
			e_s^.st.ref_dy := endpos.y - vpos^.y;
			e_s^.st.zeiger_ref := vpos;
		end{referenz auf punkt von ziel}
	end;{endpunkt referenziert}
end;{setze_referenz}


procedure TElement.setze_referenz_2(ref_p: TVerb_punkt; var vpos: PPoint);
begin{setze_referenz_2}
	if ref_p = startp then vpos := @startpos
	else if ref_p = endp then vpos := @endpos
	else vpos := NIL;
end;{setze_referenz_2}


procedure TElement.Skalierung_pos(Fall: Byte; var Skal_pos: PPosition);
begin
  if Fall = 1 then Skal_pos := s_s 
	else if Fall = 2 then Skal_pos := e_s
  else Skal_pos := NIL;
end;

procedure TElement.verschiebe_rel_nullpunkt;
var 
  pz: Longint;
begin
	for pz := 0 to tgedit(fparent).liste.Count - 1 do
  begin
    if (pelement(tgedit(fparent).liste.items[pz]).s_s.st.typ = absolut) and not pelement(tgedit(fparent).liste.items[pz]).s_s.st.null_noch_setzen and
      (pelement(tgedit(fparent).liste.items[pz]).s_s.st.ref_index <> -1) and (pelement(tgedit(fparent).liste.items[pelement(tgedit(fparent).liste.items[pz]).s_s.st.ref_index]) = @self) then
		begin
			case pelement(tgedit(fparent).liste.items[pz]).s_s.st.ref_punkt of
				startp: pelement(tgedit(fparent).liste.items[pz]).s_s.st.null := l2s(startpos);
				endp: pelement(tgedit(fparent).liste.items[pz]).s_s.st.null := l2s(endpos);
				reihe_endp: pelement(tgedit(fparent).liste.items[pz]).s_s.st.null := l2s(pvektor_reihe(@self).reihe_endpos);
			end;
			pelement(tgedit(fparent).liste.items[pz]).verschiebe_abs_versatz;
		end;
		if (pelement(tgedit(fparent).liste.items[pz]).e_s.st.typ = absolut) and not pelement(tgedit(fparent).liste.items[pz]).e_s.st.null_noch_setzen and
			(pelement(tgedit(fparent).liste.items[pz]).e_s.st.ref_index <> -1) and (pelement(tgedit(fparent).liste.items[pelement(tgedit(fparent).liste.items[pz]).e_s.st.ref_index]) = @self) then
		begin
			case pelement(tgedit(fparent).liste.items[pz]).e_s.st.ref_punkt of
				startp: pelement(tgedit(fparent).liste.items[pz]).e_s.st.null := l2s(startpos);
				endp: pelement(tgedit(fparent).liste.items[pz]).e_s.st.null := l2s(endpos);
				reihe_endp: pelement(tgedit(fparent).liste.items[pz]).e_s.st.null := l2s(pvektor_reihe(@self).reihe_endpos);
			end;
			pelement(tgedit(fparent).liste.items[pz]).verschiebe_abs_versatz;
		end;
		if pelement(tgedit(fparent).liste.items[pz]).typ = ed_vektor_reihe then
		begin
			if (pvektor_reihe(tgedit(fparent).liste.items[pz]).es_s.st.typ = absolut) and not pvektor_reihe(tgedit(fparent).liste.items[pz]).es_s.st.null_noch_setzen and
				(pvektor_reihe(tgedit(fparent).liste.items[pz]).es_s.st.ref_index <> -1) and (pelement(tgedit(fparent).liste.items[pvektor_reihe(tgedit(fparent).liste.items[pz]).es_s.st.ref_index]) = @self) then
			begin
				case pvektor_reihe(tgedit(fparent).liste.items[pz]).es_s.st.ref_punkt of
					startp: pvektor_reihe(tgedit(fparent).liste.items[pz]).es_s.st.null := l2s(startpos);
					endp: pvektor_reihe(tgedit(fparent).liste.items[pz]).es_s.st.null := l2s(endpos);
					reihe_endp: pvektor_reihe(tgedit(fparent).liste.items[pz]).es_s.st.null := l2s(pvektor_reihe(@self).reihe_endpos);
				end;
				pelement(tgedit(fparent).liste.items[pz]).verschiebe_abs_versatz;
			end;
		end;
	end;
end;

procedure TElement.verschiebe_abs_versatz;
begin
	if (s_s.st.typ = absolut) then
	begin
		if (s_s.st.xbez = konst) and ((s_s.st.xskal = '*') or (s_s.st.xskal = konstant)) then s_s.st.f_X := Startpos.x - s_s.st.Null.x;
		if (s_s.st.ybez = konst) and ((s_s.st.yskal = '*') or (s_s.st.yskal = konstant)) then s_s.st.f_y := Startpos.Y - s_s.st.Null.Y;
	end;
	if (e_s.st.typ = absolut) then
	begin
		if (e_s.st.xbez = konst) and ((e_s.st.xskal = '*') or (e_s.st.xskal = konstant)) then e_s.st.f_X := Endpos.x - e_s.st.Null.x;
		if (e_s.st.ybez = konst) and ((e_s.st.yskal = '*') or (e_s.st.yskal = konstant)) then e_s.st.f_y := Endpos.Y - e_s.st.Null.Y;
	end;
end;

procedure telement.set_puffer;
begin
	puffer_start := startpos;
	puffer_end := endpos;
end;

procedure TElement.Skalierung_festlegen;
var
	min, max: Real48;
	n: Word;
	b: shortstring;
	intervall: Real48;
	x0, y0: Integer;
	ed_skaltyp: TEd_Werkzeug;{&CK12: neue Variable}
	Fall: Byte;
	Skal_pos: Pposition;
begin{Skalierung_festlegen}
	{   Teil^.Skalierung_festlegen(ed_skaltyp,liste);}
	for Fall := 1 to 3 do if not ((Fall = 2) and (Typ = ed_Pfeil)) then
	begin
		Skalierung_pos(Fall, Skal_pos);
		if not (skal_pos = NIL) then
		begin
			{ Durch Bereichsgrenzen :}

			{Startpunkt:}
			{X-Achse}
			if Skal_pos^.st.xskaltyp = Bereich then
			begin
				loaddata(Skal_pos^.st.xskal, n, b, min, max);
				intervall := abs(max - min);
				Skal_pos^.st.f_xb := (bildprozx * bildhor * Skal_pos^.st.f_x) / intervall;
				if typ = ed_uhr then skal_pos.st.null.x := startpos.x
				else if Skal_pos^.st.null_noch_setzen then Skal_pos^.st.null.x := round(0.5 * (1 - bildprozx) * bildhor + abs(min) * Skal_pos^.st.f_xb);
			end;
			{Y-Achse}
			if Skal_pos^.st.yskaltyp = Bereich then
			begin
				loaddata(Skal_pos^.st.yskal, n, b, min, max);
				intervall := abs(max - min);
				Skal_pos^.st.f_yb := (bildprozy * bildver * Skal_pos^.st.f_y) / intervall;
				if typ = ed_uhr then skal_pos.st.null.y := startpos.y
				else if Skal_pos^.st.null_noch_setzen then Skal_pos^.st.null.y := round(0.5 * (1 - bildprozy) * bildver + abs(max) * Skal_pos^.st.f_yb);
			end;
		end;
	end;{for Fall:= 1 to 3 do}
	for Fall := 1 to 3 do if not ((Fall = 2) and (Typ = ed_Pfeil)) then
	begin
		Skalierung_pos(Fall, Skal_pos);
		if not (skal_pos = NIL) and (skal_pos.st.typ = absolut) then
		begin
			{ Durch Bezug auf Graphendarstellung }

			{Startpunkt:}
			{X-Achse}
			{&CK11: IN [...,Balken], um auch Balken als Bezugsfenster zuzulassen}
			if Skal_pos^.st.xskaltyp in [Graph, Balken] then
			begin
				{Pr¸fe Vorhandensein des Graphenfensters}
				{&CK12: unterschiedliche Bearbeitung je nach Graph oder Balken}
				if Skal_pos^.st.xskaltyp = Graph then ed_skaltyp := ed_graph
				else ed_skaltyp := ed_Balken;
				{&&} Skal_pos^.st.f_xb := maxint;{}
				{&&} if Skal_pos^.st.xfenster <= TGEdit(FParent).Liste.Count - 1 then { Index ist im erlaubten Bereich}
					{&CK12} if PELEMENT(TGEdit(FParent).Liste.at(Skal_pos^.st.xfenster))^.TYP = ed_skaltyp then
					{}
					{&&}
					begin{Index-Objekt ist tats‰chlich Graph}
						{&CK12} if ed_skaltyp = ed_Graph then Skal_pos^.st.f_xb :=
								PGrafenfenster(TGEdit(FParent).Liste.at(Skal_pos^.st.xfenster))^.Give_Scale(Skal_pos^.st.xgraphbez_x,
								Skal_pos^.st.xgraphbez_y, Skal_pos^.st.xskal, x0, y0)
								{&CK12}
						else Skal_pos^.st.f_xb :=
								{&CK12} PBalken(TGEdit(FParent).Liste.at(Skal_pos^.st.xfenster))^.Give_Scale(Skal_pos^.st.xskal, x0, y0);
						Skal_pos^.st.f_xb := Skal_pos^.st.f_xb * Skal_pos^.st.f_x;
						{&&}
					end;{}

				if (Skal_pos^.st.f_xb = maxint) then messagedlg({$ifdef usa}'Graph Scaling Error'
						{$else}{$ifdef fra}'Erreur d''Èchelle-x de graphe'
						{$else}'xGraphenskalierung fehlgeschlagen beim Element "' + Name + '" im Punkt P' + stri(fall){$endif}{$endif},
						mtError, [mbOK], 0);
				if Skal_pos^.st.null_noch_setzen then Skal_pos^.st.null.x := x0;
			end;

			{Y-Achse}
			{&CK11: IN [...,Balken], um auch Balken als Bezugsfenster zuzulassen}
			if Skal_pos^.st.yskaltyp in [Graph, Balken] then
			begin
				{&CK12: unterschiedliche Bearbeitung je nach Graph oder Balken}
				if Skal_pos^.st.yskaltyp = Graph then ed_skaltyp := ed_graph
				else ed_skaltyp := ed_Balken;
				{&&} {Pr¸fe Vorhandensein des Graphenfensters}
				{&&} Skal_pos^.st.f_yb := maxint;{}
				{&&} if Skal_pos^.st.yfenster <= TGEdit(FParent).Liste.Count - 1 then { Index ist im erlaubten Bereich}
					{&CK12} if PELEMENT(TGEdit(FParent).Liste.at(Skal_pos^.st.yfenster))^.TYP = ed_skaltyp then
					{}
					{&&}
					begin{Index-Objekt ist tats‰chlich Graph}
						{&CK12} if ed_skaltyp = ed_Graph{&&} then Skal_pos^.st.f_yb :=
								PGrafenfenster(TGEdit(FParent).Liste.at(Skal_pos^.st.yfenster))^.Give_Scale(Skal_pos^.st.ygraphbez_x,
								Skal_pos^.st.ygraphbez_y, Skal_pos^.st.yskal, x0, y0)
								{&CK12}
						else Skal_pos^.st.f_yb :=
								{&CK12} PBalken(TGEdit(FParent).Liste.at(Skal_pos^.st.yfenster))^.Give_Scale(Skal_pos^.st.yskal, x0, y0);
						Skal_pos^.st.f_yb := Skal_pos^.st.f_yb * Skal_pos^.st.f_y;
						{&&}
					end;
				if (Skal_pos^.st.f_yb = maxint) then messagedlg({$ifdef usa}'Graph Scaling Error'
						{$else}{$ifdef fra}'Erreur d''Èchelle-y de graphe'
						{$else}'yGraphenskalierung fehlgeschlagen "' + Name + '" im Punkt P' + stri(fall){$endif}{$endif},
						mtError, [mbOK], 0);
				if Skal_pos^.st.null_noch_setzen then Skal_pos^.st.null.y := y0;
			end;
		end;{if not(skal_pos=nil) then}
	end;{for fall:=1 to 3 do}

	for Fall := 1 to 3 do if not ((Fall = 2) and (Typ = ed_Pfeil)) then
	begin
		Skalierung_pos(Fall, Skal_pos);
		if not (skal_pos = NIL) then
		begin
			{ y wie x skalieren:}
			if Skal_pos^.st.yskaltyp = WieX then Skal_pos^.st.f_yb := Skal_pos^.st.f_xb;
			if Skal_pos^.st.xskaltyp = Wiey then Skal_pos^.st.f_xb := Skal_pos^.st.f_yb;
		end;
	end;{for fall:=1 to 3 do}
end;{Skalierung_festlegen}

procedure TElement.polarskalierung_festlegen;
begin
	if s_s.st.ref_pol then
	begin
		if (s_s.st.xbez = konst) then
		begin
			if s_s.st.null_noch_setzen then s_s.st.f_xb := 0
			else
				if s_s.st.ref_index <> -1 then s_s.st.f_xb := sqrt(sqr(startpos.x - s_s.st.zeiger_ref^.x) + sqr(startpos.y - s_s.st.zeiger_ref^.y))
				else s_s.st.f_xb := sqrt(sqr(startpos.x - s_s.st.null.x) + sqr(startpos.y - s_s.st.null.y));
		end;
		if (s_s.st.ybez = konst) then
		begin
			if s_s.st.null_noch_setzen then s_s.st.f_yb := 0
			else
				if s_s.st.ref_index <> -1 then
				begin
					if startpos.x > s_s.st.zeiger_ref^.x then s_s.st.f_yb := arctan((- startpos.y + s_s.st.zeiger_ref^.y) / (startpos.x - s_s.st.zeiger_ref^.x)) * 180 / pi
					else if startpos.x < s_s.st.zeiger_ref^.x then s_s.st.f_yb := arctan((- startpos.y + s_s.st.zeiger_ref^.y) / (startpos.x - s_s.st.zeiger_ref^.x)) * 180 / pi + 180
					 else s_s.st.f_yb := 90 * signum(- startpos.y + s_s.st.zeiger_ref^.y);
				end
				else
				begin
					if startpos.x > s_s.st.null.x then s_s.st.f_yb := arctan((- startpos.y + s_s.st.null.y) / (startpos.x - s_s.st.null.x)) * 180 / pi
					else if startpos.x < s_s.st.null.x then s_s.st.f_yb := arctan((- startpos.y + s_s.st.null.y) / (startpos.x - s_s.st.null.x)) * 180 / pi + 180
						else s_s.st.f_yb := 90 * signum(- startpos.y + s_s.st.null.y);
				end;
		end;
	end;
	if e_s.st.ref_pol then
	begin
		if (e_s.st.xbez = konst) then
		begin
			if e_s.st.null_noch_setzen then e_s.st.f_xb := 0
			else
				if e_s.st.ref_index <> -1 then e_s.st.f_xb := sqrt(sqr(endpos.x - e_s.st.zeiger_ref^.x) + sqr(endpos.y - e_s.st.zeiger_ref^.y))
				else e_s.st.f_xb := sqrt(sqr(endpos.x - e_s.st.null.x) + sqr(endpos.y - e_s.st.null.y));
		end;
		if (e_s.st.ybez = konst) then
		begin
			if e_s.st.null_noch_setzen then e_s.st.f_yb := 0
			else
				if e_s.st.ref_index <> -1 then
				begin
					if endpos.x > e_s.st.zeiger_ref^.x then e_s.st.f_yb := arctan((- endpos.y + e_s.st.zeiger_ref^.y) / (endpos.x - e_s.st.zeiger_ref^.x)) * 180 / pi
					else if endpos.x < e_s.st.zeiger_ref^.x then e_s.st.f_yb := arctan((- endpos.y + e_s.st.zeiger_ref^.y) / (endpos.x - e_s.st.zeiger_ref^.x)) * 180 / pi + 180
						else e_s.st.f_yb := 90 * signum(- endpos.y + e_s.st.zeiger_ref^.y);
				end
				else
				begin
					if endpos.x > e_s.st.null.x then e_s.st.f_yb := arctan((- endpos.y + e_s.st.null.y) / (endpos.x - e_s.st.null.x)) * 180 / pi
					else if endpos.x < e_s.st.null.x then e_s.st.f_yb := arctan((- endpos.y + e_s.st.null.y) / (endpos.x - e_s.st.null.x)) * 180 / pi + 180
						else e_s.st.f_yb := 90 * signum(- endpos.y + e_s.st.null.y);
				end;
		end;
	end;
end;

procedure TElement.AktualisiereSkalen(Liste: PCollectionX);
var Zaehler: Integer;
begin
	for Zaehler := 0 to Liste.Count - 1 do if (PElement(Liste.Items[Zaehler]).Typ = ed_Skala) and (PSkala(Liste.Items[Zaehler]).ReferenzName = Name) then PSkala(Liste.Items[Zaehler]).BerechneSkala;
end;

{ ***************** }
{ *    TZLinie    * }
{ ***************** }

constructor TZLinie.INIT(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);
begin
  Telement.INIT(Position1, Position2, lfarb, ffarb, markiert_, nparent);
  typ := ed_zlinie;
end;

procedure TZLinie.Zeichnen(DC: HDC);
var
	stift, alterstift: hpen;
	NewRop,
	saverop: Integer;
begin{Zeichen}
	if not sichtbar then exit;

	if liniendicke = 0 then stift := createpen(ps_null, 1,l_farbe){&SB122: ge‰ndert}
	else stift := createpen(linienmuster, liniendicke, l_farbe);

	alterstift := selectobject(DC, stift);
	{  NewRop := r2_notxorpen;} {Die auskommentierten Zeilen ermˆglichen Zeichnen im XOR-Stil}
	{  Saverop := setrop2(DC,NewROP);}
	moveto(DC, startpos.x, startpos.y);
	lineto(DC, endpos.x, endpos.y);
	{  SetRop2(DC,SaveRop);}
	selectobject(DC, alterstift);
	deleteobject(Stift);
	if markiert then Zeichne_marken(DC);
	if s_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_s);
	if e_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_e);
end;{Zeichnen}

procedure TZLinie.zeichne_animation(DC: HDC);
var
	puffer1, puffer2: Tpoint;
begin
	if not sichtbar then exit;
	
	puffer1 := startpos;{Neue Koordinaten sichern}
  puffer2 := endpos;

  startpos := puffer_start;{alte Koordinaten aufnehmen}
  endpos := puffer_end;

  if not ((s_s^.st.typ = fixiert) and (e_s^.st.typ = fixiert)) then
  begin
    if not pakmaform.global_zwischenspeichern then {&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
      if not (Stempeln and stempel_ein_glob) then Loeschen(DC);
    startpos := puffer1;{Neue Koordinaten aufnehmen}
    endpos := puffer2;
    zeichnen(DC)
  end;
end;


procedure TZLinie.Loeschen(DC: HDC);
var 
  alterstift,
  stift: Hpen;
begin{Loeschen}
  if not sichtbar then exit;

  if (linienmuster <> ps_null) and (liniendicke <> 0) then stift := createpen(ps_solid, liniendicke, f_weiss){&SB102: ge‰ndert}
  else stift := createpen(ps_null, liniendicke, f_weiss);

  alterstift := selectobject(DC, stift);
  moveto(DC, startpos.x, startpos.y);
  lineto(DC, endpos.x, endpos.y);
  selectobject(DC, alterstift);
  deleteobject(stift);
  if markiert then loesche_marken(DC);
end;{Loeschen}


function TZLinie.Punkt_innerhalb(DC: HDC; Punkt: Tpoint): Byte;
begin
  punkt_innerhalb := 255;
  begin
    if abstand_p_l(DC, startpos, endpos, punkt) < 2 then
    begin
      markiert := True;
      if not (markiert) then loesche_marken(DC);
      punkt_innerhalb := 0;
      zeichnen(DC);
    end;
  end;
end;

{%PK neu}
procedure TZLinie.Element_Kopieren(var P: PElement);
var 
  Elem: PZLinie;
begin
  Elem := new(PZLinie, Init(startpos, endpos, l_farbe, f_farbe, True, fparent));
  inherited Element_Kopieren(PElement(Elem));
  P := Elem;
end;

{ ***************** }
{ *  TZRechteck   * }
{ ***************** }

constructor TZRechteck.INIT(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);
begin
  Telement.INIT(Position1, Position2, lfarb, ffarb, markiert_, nparent);
  typ := ed_zrechteck;
end;

procedure TZRechteck.Zeichnen(DC: HDC);
var
	stift, alterstift: hpen;
	pinsel, alterpinsel: hbrush;
	lopin: TLogbrush;
	recht: Trect;
begin{Zeichnen}
	if not sichtbar then exit;
	rechteck(startpos.x, startpos.y, endpos.x, endpos.y, recht);
	lopin.lbcolor := f_farbe;
  if f_farbe = f_keine then lopin.lbstyle := bs_null 
  else lopin.lbstyle := bs_solid;{&SB102: ge‰ndert}
  pinsel := createbrushindirect(lopin);
  if liniendicke = 0 then stift := createpen(ps_null, 1,l_farbe)
  else stift := createpen(linienmuster, liniendicke, l_farbe);

  alterstift := selectobject(DC, stift);
  alterpinsel := selectobject(DC, Pinsel);

  rectangle(DC, recht.left, recht.top, recht.right, recht.bottom);

  selectobject(DC, alterpinsel);
  selectobject(DC, alterstift);
  deleteobject(Stift);
  deleteobject(pinsel);
  if markiert then Zeichne_marken(DC);
  if s_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_s);
  if e_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_e);
end;{Zeichnen}

procedure TZRechteck.Loeschen(DC: HDC);
var
	stift, alterstift: hpen;
	pinsel, alterpinsel: hbrush;
	lopin: TLogbrush;
	recht: Trect;
begin{Loeschen}
	if not sichtbar then exit;

	rechteck(startpos.x, startpos.y, endpos.x, endpos.y, recht);

	if f_farbe = f_keine then lopin.lbstyle := bs_null
	else lopin.lbstyle := bs_solid;{&SB102: ge‰ndert}
	lopin.lbcolor := f_weiss;
	pinsel := createbrushindirect(lopin);
	if (linienmuster <> ps_null) and (liniendicke <> 0) then stift := createpen(ps_solid, liniendicke, f_weiss)
	else stift := createpen(ps_null, liniendicke, f_weiss);

	alterstift := selectobject(DC, stift);
	alterpinsel := selectobject(DC, Pinsel);

	rectangle(DC, recht.left, recht.top, recht.right, recht.bottom);

	selectobject(DC, alterpinsel);
	selectobject(DC, alterstift);
	deleteobject(Stift);
	deleteobject(pinsel);
	if markiert then loesche_marken(DC);
end;{loeschen}

{%PK neu}
procedure TZREchteck.Element_Kopieren(var P: PElement);
var 
  Elem: PZRechteck;
begin
  Elem := new(PZRechteck, Init(startpos, endpos, l_farbe, f_farbe, True, fparent));
  inherited Element_Kopieren(PElement(Elem));
  P := Elem;
end;


(*{ ***************** }
{ *    TVektor    * }
{ ***************** }

procedure TVektor.INIT(Position1,Position2 : Tpoint;lfarb,ffarb : TcoloR;markiert_:boolean);
begin
		 Telement.INIT(Position1,Position2,lfarb,ffarb,markiert_);
		 typ := ed_vektor;
end;


Procedure TVektor.Zeichnen(DC :HDC);
begin {Zeichen}
  zeichne_vektor(DC,Startpos,endpos,l_breite,l_farbe,true);
  if markiert then zeichne_marken(DC);
end;  {Zeichnen}

Procedure TVektor.Loeschen(DC :HDC);
var alterstift,
		stift : Hpen;
begin {Loeschen}
	zeichne_vektor(DC,startpos,endpos,l_breite,f_weiss,true);
	if markiert then loesche_marken(DC);
end;  {Loeschen}


FUNCTION  TVektor.Punkt_innerhalb(DC:HDC;Punkt : Tpoint) : Byte;
begin
punkt_innerhalb := 255;
begin
if abstand_p_l(DC,startpos,endpos,punkt) < 2 then
  begin
   markiert := true;
   if not(markiert) then loesche_marken(DC);
   punkt_innerhalb := 0;
   zeichnen(DC);
	end;
end;
end;

FUNCTION Tvektor.Eigenschaften(Ap:tform) : boolean;
var eingabe : PVektor_diag;
		inhalt : PEigenschaften;
begin
 eigenschaften := false;
 new(inhalt);
  inhalt^.xbez := e_s^.st.xbez;
	inhalt^.ybez := e_s^.st.ybez;
	inhalt^.xfaktor := e_s^.st.f_xb;
	inhalt^.yfaktor := e_s^.st.f_yb;
 eingabe := new( PVektor_diag,Init(ap,id_d_vektor,inhalt));

 if application^.execdialog(eingabe) = id_ok then
   begin
		 eigenschaften := true;
     e_s^.st.xbez := inhalt^.xbez;
		 e_s^.st.f_xb  := inhalt^.xfaktor;
     e_s^.st.f_x := 1;
		 e_s^.st.ybez := inhalt^.ybez;
		 e_s^.st.f_yb  := inhalt^.yfaktor;
		 e_s^.st.f_y := 1;
     e_s^.st.typ  := absolut;
     e_s^.st.xskaltyp := nicht;
     e_s^.st.yskaltyp := nicht;
		 e_s^.st.null.x := 0;
     e_s^.st.null.y := 0;
   end;
dispose(inhalt);
end;


PROCEDURE TVektor.Berechne_absolut;
BEGIN {berechne_absolut}
  puffer_start := startpos;
	puffer_end   := endpos;

  IF (s_s^.st.typ <> mitbewegen) and (s_s^.st.typ <> referenz)
	THEN s_s^.bild_k(startpos);

{   IF (e_s^.st.typ <> mitbewegen) and (e_s^.st.typ <> referenz)
  THEN e_s^.bild_k(endpos);}

END;  {berechne_absolut}

PROCEDURE TVektor.Berechne_referenziert;
BEGIN {berechne_referenziert}
	IF (s_s^.st.typ = referenz) THEN s_s^.bild_k(startpos);

  {Koordinaten des Endpunkts berechnen:}
   e_s^.bild_k(endpos);
   endpos.x := startpos.x + endpos.x;
	 endpos.y := startpos.y + endpos.y;

END;  {berechne_referenziert}

PROCEDURE TVektor.Berechne_mitlaufen;
BEGIN {berechne_mitlaufen}
{   if s_s^.st.typ = mitbewegen then
   begin
   startpos.x := endpos.x + s_s^.st.ref_dx;
	 startpos.y := endpos.y + s_s^.st.ref_dy;
   end
 else
     if e_s^.st.typ = mitbewegen then
		 begin
     endpos.x := startpos.x + e_s^.st.ref_dx;
     endpos.y := startpos.y + e_s^.st.ref_dy;
     end; 
          }
END;  {berechne_mitlaufen}

 *)

{ ****************** }
{ *    TVektor    * } {&TU27:}{&TU31: Umbenannt VektorN nach Vektor}
{ ****************** }

constructor TVektor.Init(Position1, Position2: TPoint; LFarb, FFarb: TcoloR; Markiert_: Boolean; nparent: TForm);
begin
  TElement.Init(Position1, Position2, LFarb, FFarb, Markiert_, nparent);
  Darstellung := 0;
  Typ := ED_Vektor;
  e_s.st.null_noch_setzen := False;
  e_s.st.typ := absolut;
  e_s.st.ref_index := tgedit(fparent).liste.Count;
  e_s.st.ref_punkt := startp;
	e_s.st.zeiger_ref := @startpos;
  e_s.st.null := l2s(startpos);
  e_s.st.f_x := 0;
  e_s.st.f_y := 0;
  in_hintergrund_zeichnen := False;
end;

procedure TVektor.Zeichnen(DC: HDC);
begin{Zeichen}
  if not sichtbar then exit;
  if liniendicke = 0 then temp_linienmuster := ps_null 
  else temp_linienmuster := linienmuster;{&SB102: neu}
  temp_liniendicke := liniendicke;

  case Darstellung of
    0: Zeichne_Vektor(DC, StartPos, EndPos, liniendicke, L_Farbe, True, True);
    1: Zeichne_Vektor(DC, StartPos, EndPos, liniendicke, L_Farbe, False, True);
    2: Zeichne_Vektor_Doppelt(DC, StartPos, EndPos, L_Farbe, F_Farbe);
  end;
  if Markiert then Zeichne_Marken(DC);
  if s_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_s);
  if e_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_e);
end;{Zeichnen}

procedure TVektor.Loeschen(DC: HDC);
begin{Loeschen}
  if not sichtbar then exit;

  if (linienmuster <> ps_null) and (liniendicke <> 0) then temp_linienmuster := ps_solid 
  else temp_linienmuster := ps_null;
  {&SB102: neu}
  temp_liniendicke := liniendicke;

  case Darstellung of
    0: Zeichne_Vektor(DC, StartPos, EndPos, liniendicke, F_Weiss, True, True);
    1: Zeichne_Vektor(DC, StartPos, EndPos, liniendicke, F_Weiss, False, True);
    2: Zeichne_Vektor_Doppelt(DC, StartPos, EndPos, F_Weiss, F_Weiss);
  end;
  if Markiert then Loesche_Marken(DC);
end;{Loeschen}

function TVektor.Punkt_Innerhalb(DC: HDC; Punkt: TPoint): Byte;
begin
  punkt_innerhalb := 255;
  case Darstellung of
    0,1: if Abstand_P_L(DC, StartPos, EndPos, Punkt) < 2 then
      begin
        Markiert := True;
        Punkt_Innerhalb := 0;
        Zeichnen(DC);
      end 
      else Punkt_Innerhalb := 255;
    2: if PtinRegion(GetVektorDoppeltRgn(StartPos, EndPos), Punkt.x, Punkt.y) then
      begin
        Markiert := True;
        Punkt_Innerhalb := 0;
        Zeichnen(DC);
      end 
      else Punkt_Innerhalb := 255;
  end;
end;

function tvektor.eigenschaften(ap: TForm): Boolean;
begin
(*	if (e_s.st.typ=absolut) and (e_s.st.ref_index=tgedit(fparent).liste.indexof(@self)) and (e_s.st.xskaltyp=nicht) then e_s.st.f_x:=e_s.st.f_xb;
	if (e_s.st.typ=absolut) and (e_s.st.ref_index=tgedit(fparent).liste.indexof(@self)) and (e_s.st.yskaltyp=nicht) then e_s.st.f_y:=e_s.st.f_yb;*)
	eigenschaften := telement.eigenschaften(ap);
(*	if (e_s.st.typ=absolut) and (e_s.st.ref_index=tgedit(fparent).liste.indexof(@self)) and (e_s.st.xskal=e_s.st.xbez) and (e_s.st.xskaltyp=bereich) then
	begin
		e_s.st.xskaltyp:=nicht;
		e_s.st.f_xb:=e_s.st.f_x;
	end;
	if (e_s.st.typ=absolut) and (e_s.st.ref_index=tgedit(fparent).liste.indexof(@self)) and (e_s.st.yskal=e_s.st.ybez) and (e_s.st.yskaltyp=bereich) then
	begin
		e_s.st.yskaltyp:=nicht;
		e_s.st.f_yb:=e_s.st.f_y;
	end;*)
end;

(*FUNCTION TVektor.Eigenschaften(AP : tform) : Boolean;
var i:integer;
		tempstring:string;
Begin
 Eigenschaften := False;
	d_vektor.cid_vek_x.items.clear;
	d_vektor.cid_vek_y.items.clear;
	if e_s^.st.xbez<>'*' then d_vektor.cid_vek_x.items.add(e_s^.st.xbez);
	if e_s^.st.ybez<>'*' then d_vektor.cid_vek_y.items.add(e_s^.st.ybez);
		 for i:=1 to Variable_MaxAnzahl do
		 begin
		 tempstring := VarlistFeld^.varName[i];     {&CK3:Feldname geÑndert(3x)}
		 if VarlistFeld^.Dimension[i]>1 then tempstring:=VarlistFeld^.Get_IndexList_by_Varname(tempstring);{Indexstring anhÑngen}
		 if tempstring <> '' then
			 begin
				 if isnewitem(d_Vektor.cid_vek_x,tempstring) then d_Vektor.cid_vek_x.items.add(tempstring);
					if isnewitem(d_Vektor.cid_vek_y,tempstring) then d_Vektor.cid_vek_y.items.add(tempstring);
			 end;
		 end;
	if isnewitem(d_Vektor.cid_vek_x,konstant) then d_Vektor.cid_vek_x.items.add(konstant);
	if isnewitem(d_Vektor.cid_vek_y,konstant) then d_Vektor.cid_vek_y.items.add(konstant);
	d_Vektor.cid_vek_x.itemindex:=getitemnr(d_Vektor.cid_vek_x,konstant);
	d_Vektor.cid_vek_y.itemindex:=getitemnr(d_Vektor.cid_vek_y,konstant);
	d_vektor.eid_vek_fx.text:='1';
	d_vektor.eid_vek_fy.text:='1';
	 if e_s^.st.xbez <> '*' then    {Vorbelegung nˆtig}
	 begin
		 d_Vektor.cid_vek_x.itemindex:=0;
		 d_Vektor.cid_vek_y.itemindex:=0;
		 d_vektor.eid_vek_fx.text:=strr(e_s^.st.f_xb,2);
		 d_vektor.eid_vek_fy.text:=strr(e_s^.st.f_yb,2);
	 end;
	 Case Darstellung of
		 0: d_vektor.rid_vek_normal.checked:=true;
		 1: d_vektor.rid_vek_schmal.checked:=true;
		 2: d_vektor.rid_vek_doppelt.checked:=true;
	 end;
 If d_vektor.showmodal=mrok then
	Begin
	 Eigenschaften := True;
	 e_s^.st.xbez:=d_vektor.cid_vek_x.text;
	 e_s^.st.f_xb:=valr(d_vektor.eid_vek_fx.text);
	 E_S^.ST.F_x := 1;
	 e_s^.st.ybez:=d_vektor.cid_vek_y.text;
	 E_S^.ST.F_yB :=valr(d_vektor.eid_vek_fy.text);
	 E_S^.ST.F_y := 1;
	 E_S^.ST.Typ := Absolut;
	 E_S^.ST.xSkalTyp := Nicht;
	 E_S^.ST.ySkalTyp := Nicht;
	 E_S^.ST.Null.x := 0;
	 E_S^.ST.Null.y := 0;
	if d_Vektor.rid_vek_schmal.checked then darstellung:=1;
	if d_Vektor.rid_vek_normal.checked then darstellung:=0;
	if d_Vektor.rid_vek_doppelt.checked then darstellung:=2;
	End;
End;*)

(*FUNCTION TVektor.Eigenschaften(AP : tform) : Boolean;
var i:integer;
		tempstring:string;
		ppos:pposition;

		FUNCTION Bezugsfenster(horizontal:boolean):Integer;
		Var i,N,pz : Integer;
				nbez:pointer;
				ergebnis:boolean;

		BEGIN {Bezugsfenster}
		if horizontal then
		begin
			if tgedit(fparent).bezug_graphx <> -1 then
			begin
				bezugsfenster := tgedit(fparent).bezug_graphx;
				ergebnis:=true;
			end
			else ergebnis:=false;
		end
		else
		begin
			if tgedit(fparent).bezug_graphy <> -1 then
			begin
				bezugsfenster := tgedit(fparent).bezug_graphy;
				ergebnis:=true;
			end
			else ergebnis:=false;
		end;
		if not ergebnis then
		begin
			N := 0;
			for i := 0 to tgedit(fparent).liste^.count-1 do
				if PElement(tgedit(fparent).Liste^.at(i))^.typ = ed_graph then inc(N);
			IF N = 0 THEN
				Begin
					Messagedlg({$ifdef usa}'No Diagram Window present!'
															{$else}{$ifdef fra}'Plus de fenÍtre ‡ graphes!'
															{$else}'Kein Graphenfenster vorhanden!'{$endif}{$endif},
															mterror,[mbok],0);
					Bezugsfenster := -1;
				End;

			IF N >= 1 THEN
			begin
				nbez:=nil;
				pz:=0;
				repeat
					if pelement(tgedit(fparent).liste^.items[pz])^.typ=ed_graph then nbez:=pelement(tgedit(fparent).liste^.items[pz]);
					inc(pz);
				until (pz=tgedit(fparent).liste^.count) or (nbez<>nil);
				Bezugsfenster := tgedit(fparent).Liste^.indexOf(nbez);
			end;
		END;
		END;  {Bezugsfenster}

Begin
 Eigenschaften := False;
	d_vektor.cid_vek_x.items.clear;
	d_vektor.cid_vek_y.items.clear;
	if e_s^.st.xbez<>'*' then d_vektor.cid_vek_x.items.add(e_s^.st.xbez);
	if e_s^.st.ybez<>'*' then d_vektor.cid_vek_y.items.add(e_s^.st.ybez);
		 for i:=1 to Variable_MaxAnzahl do
		 begin
		 tempstring := VarlistFeld^.varName[i];     {&CK3:Feldname geÑndert(3x)}
		 if VarlistFeld^.Dimension[i]>1 then tempstring:=VarlistFeld^.Get_IndexList_by_Varname(tempstring);{Indexstring anhÑngen}
		 if tempstring <> '' then
			 begin
				 if isnewitem(d_Vektor.cid_vek_x,tempstring) then d_Vektor.cid_vek_x.items.add(tempstring);
					if isnewitem(d_Vektor.cid_vek_y,tempstring) then d_Vektor.cid_vek_y.items.add(tempstring);
			 end;
		 end;
	if isnewitem(d_Vektor.cid_vek_x,konstant) then d_Vektor.cid_vek_x.items.add(konstant);
	if isnewitem(d_Vektor.cid_vek_y,konstant) then d_Vektor.cid_vek_y.items.add(konstant);
	d_Vektor.cid_vek_x.itemindex:=getitemnr(d_Vektor.cid_vek_x,konstant);
	d_Vektor.cid_vek_y.itemindex:=getitemnr(d_Vektor.cid_vek_y,konstant);
	d_vektor.eid_vek_fx.text:='1';
	d_vektor.eid_vek_fy.text:='1';
	 if e_s^.st.xbez <> '*' then    {Vorbelegung nˆtig}
	 begin
		 d_Vektor.cid_vek_x.itemindex:=0;
		 d_Vektor.cid_vek_y.itemindex:=0;
		 d_vektor.eid_vek_fx.text:=strr(e_s^.st.f_xb,2);
		 d_vektor.eid_vek_fy.text:=strr(e_s^.st.f_yb,2);
	 end;
	 Case Darstellung of
		 0: d_vektor.rid_vek_normal.checked:=true;
		 1: d_vektor.rid_vek_schmal.checked:=true;
		 2: d_vektor.rid_vek_doppelt.checked:=true;
	 end;
 d_vektor.eingabe:=e_s^.st;
 IF (tgedit(fparent).bezug_graphx=-1) then d_vektor.isbalkenx:=false else if (PElement(tgedit(fparent).Liste^.at(tgedit(fparent).bezug_graphx))^.typ = ed_balken) then d_vektor.isbalkenx:=true else d_vektor.isbalkenx:=false;
 IF (tgedit(fparent).bezug_graphy=-1) then d_vektor.isbalkenx:=false else if (PElement(tgedit(fparent).Liste^.at(tgedit(fparent).bezug_graphy))^.typ = ed_balken) then d_vektor.isbalkeny:=true else d_vektor.isbalkeny:=false;
 If d_vektor.showmodal=mrok then
	Begin
	 Eigenschaften := True;
	 e_s^.st.xbez:=d_vektor.cid_vek_x.text;
	 e_s^.st.f_xb:=valr(d_vektor.eid_vek_fx.text);
	 E_S^.ST.F_x := 1;
	 e_s^.st.ybez:=d_vektor.cid_vek_y.text;
		E_S^.ST.F_yB :=valr(d_vektor.eid_vek_fy.text);
	 E_S^.ST.F_y := 1;
	 E_S^.ST.Typ := Absolut;
	 E_S^.ST.xSkalTyp := Nicht;
	 E_S^.ST.ySkalTyp := Nicht;
	 E_S^.ST.Null.x := 0;
	 E_S^.ST.Null.y := 0;

	 e_s^.st.xskal:=d_vektor.cabs_xskal.text;
	 e_s^.st.yskal:=d_vektor.cabs_yskal.text;
	 e_s^.st.xgraphbez_x:=trim(copy(d_vektor.cabs_xgraphbez.text,1,pos('->',d_vektor.cabs_xgraphbez.text)-2));
	 e_s^.st.xgraphbez_y:=trim(copy(d_vektor.cabs_xgraphbez.text,pos('->',d_vektor.cabs_xgraphbez.text)+3,entry));
	 e_s^.st.ygraphbez_x:=trim(copy(d_vektor.cabs_ygraphbez.text,1,pos('->',d_vektor.cabs_ygraphbez.text)-2));
	 e_s^.st.ygraphbez_y:=trim(copy(d_vektor.cabs_ygraphbez.text,pos('->',d_vektor.cabs_ygraphbez.text)+3,entry));
	 if d_vektor.rabs_xbereich.checked then e_s^.st.xskaltyp:=bereich;
	 if d_vektor.rabs_xgraph.checked then e_s^.st.xskaltyp:=graph;
	 if d_vektor.rabs_xbalken.checked then e_s^.st.xskaltyp:=balken;
	 if d_vektor.rabs_ybereich.checked then e_s^.st.yskaltyp:=bereich;
	 if d_vektor.rabs_ygraph.checked then e_s^.st.yskaltyp:=graph;
	 if d_vektor.rabs_ybalken.checked then e_s^.st.yskaltyp:=balken;
	 if d_vektor.rid_y_wie_x.checked then e_s^.st.yskaltyp:=wiex;
	 if d_vektor.rid_x_wie_y.checked then e_s^.st.xskaltyp:=wiey;
	 ppos:=nil;
	 verbindung_absolut_get(@e_s^.st,ppos);
	 if ppos<>nil then
		begin
		 ppos^.st.xbez := e_s^.st.xbez;
		 ppos^.st.ybez := e_s^.st.ybez;
		 ppos^.st.f_x  := e_s^.st.f_xb;
		 ppos^.st.f_y  := e_s^.st.f_yb;
		 ppos^.st.typ  := absolut;

		 ppos^.st.xskal := e_s^.st.xskal;
		 ppos^.st.xskaltyp := e_s^.st.xskaltyp;
		 ppos^.st.xgraphbez_x := e_s^.st.xgraphbez_x;
		 ppos^.st.xgraphbez_y := e_s^.st.xgraphbez_y;

{&CK11: IN [...,Balken], um auch Balken als Bezugsfenster zuzulassen}
		 if ppos^.st.xskaltyp in [Graph,Balken] THEN
		 BEGIN { Graphenauswahl }
		 ppos^.st.xfenster :=bezugsfenster(true);
		 if ppos^.st.xfenster = -1 THEN
			 Begin
			 messagedlg({$ifdef usa}'No Diagram is linked'
													{$else}{$ifdef fra}'Relation avec graphe non Ètablie'
													{$else}'Keine Verbindung zu Graphen hergestellt'{$endif}{$endif},
													 mterror,[mbok],0);
			 ppos^.st.xskaltyp := Bereich;
			 end
			 else
			 if ppos^.st.xfenster = -2 THEN
				 BEGIN
//				 FensterZeiger := @ppos^.st.xfenster;
				 END;
		 END;  { Graphenauswahl }

			 { Fenster-Bezug !!!!!!!!!!!}
		 ppos^.st.yskal := e_s^.st.yskal;
		 ppos^.st.yskaltyp := e_s^.st.yskaltyp;
		 ppos^.st.ygraphbez_x := e_s^.st.ygraphbez_x;
		 ppos^.st.ygraphbez_y := e_s^.st.ygraphbez_y;
			 { Fenster-Bezug !!!!!!!!!!!}

{&CK11: IN [...,Balken], um auch Balken als Bezugsfenster zuzulassen}
		 if ppos^.st.yskaltyp in [Graph,Balken] THEN
		 BEGIN { Graphenauswahl }
		 ppos^.st.yfenster := bezugsfenster(false);
		 if ppos^.st.yfenster = -1 THEN
			 Begin
			 messagedlg({$ifdef usa}'No Diagram is linked'
													{$else}{$ifdef fra}'Relation avec graphe non Ètablie'
													{$else}'Keine Verbindung zu Graphen hergestellt'{$endif}{$endif},
													mterror,[mbok],0);
			 ppos^.st.yskaltyp := Bereich;
			 end;
		 END;  { Graphenauswahl }

		end;

	if d_Vektor.rid_vek_schmal.checked then darstellung:=1;
	if d_Vektor.rid_vek_normal.checked then darstellung:=0;
	if d_Vektor.rid_vek_doppelt.checked then darstellung:=2;
	End;
End;*)

(*PROCEDURE TVektor.Berechne_Absolut;
BEGIN {berechne_absolut}
if e_s.st.xskaltyp<>nicht then telement.berechne_absolut
else
begin
	Puffer_Start := startpos;
	puffer_end   := endpos;

	IF (s_s^.st.typ <> mitbewegen) and (s_s^.st.typ <> referenz)
	THEN s_s^.bild_k(startpos);

end;
END;  {berechne_absolut}*)

(*PROCEDURE TVektor.Berechne_referenziert;
BEGIN {berechne_referenziert}
if e_s.st.xskaltyp<>nicht then telement.berechne_referenziert
else
begin
	IF (s_s^.st.typ = referenz) THEN s_s^.bild_k(startpos);

//	IF (e_s^.st.typ = referenz) THEN e_s^.bild_k(endpos);
	{Koordinaten des Endpunkts berechnen:}
	 e_s^.bild_k(endpos);
	 endpos.x := startpos.x + endpos.x;
	 endpos.y := startpos.y + endpos.y;
end;
END;  {berechne_referenziert}*)

(*PROCEDURE TVektor.Berechne_mitlaufen;
BEGIN {berechne_mitlaufen}
{   if s_s^.st.typ = mitbewegen then
	 begin
	 startpos.x := endpos.x + s_s^.st.ref_dx;
	 startpos.y := endpos.y + s_s^.st.ref_dy;
	 end
 else
		 if e_s^.st.typ = mitbewegen then
		 begin
		 endpos.x := startpos.x + e_s^.st.ref_dx;
		 endpos.y := startpos.y + e_s^.st.ref_dy;
		 end;
					}
END;  {berechne_mitlaufen}*)


procedure TVektor.Element_Kopieren(var P: PElement);
var
	Elem: PVektor;
begin
	Elem := new(Pvektor, Init(startpos, endpos, l_farbe, f_farbe, True, fparent));
	inherited Element_Kopieren(PElement(Elem));
  Elem^.Darstellung := Darstellung;
  elem.relativ_zu_fuss := relativ_zu_fuss;
  //Elem^.e_s^.st.typ:=absolut;
  P := Elem;
end;

{ ***************** }
{ *    TPfeil    * }
{ ***************** }

constructor TPfeil.INIT(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);
begin
	Telement.INIT(Position1, Position2, lfarb, ffarb, markiert_, nparent);
	typ := ed_pfeil;
	Laenge := 70;
	breite_f := 1;
	breite.Name := '*';
	dreh_mitte := False;
	Editierbreite := 20;
	alter_wert := 20;
	in_hintergrund_zeichnen := False;
end;

procedure TPfeil.AusgabeInit;
var
	maxwert, minwert: Real48;
	dum_s: shortstring;
	dum_i: Word;
begin
	Telement.ausgabeinit;
	if loaddata(breite.Name, dum_i, dum_s, minwert, maxwert) then
	begin
		if maxwert < abs(minwert) then maxwert := abs(minwert);
		lauf_faktor := max_breite / maxwert;
	end
	else;
	lauf_faktor := 1;
	e_s.st.xskaltyp := nicht;
	e_s.st.yskaltyp := nicht;
end;

procedure TPfeil.Zeichnen(DC: HDC);
var
	breite_wert: Integer;
	richtung: Real48;
begin{Zeichen}
	if not sichtbar then exit;

	if liniendicke = 0 then temp_linienmuster := ps_null
	else temp_linienmuster := linienmuster;{&SB102: neu}
	temp_liniendicke := liniendicke;

	{  breite_wert := round(max_breite*breite_f);}
	//	breite_wert := editierbreite;
	zeichne_pfeil(DC, startpos, endpos, alter_wert, laenge, dreh_mitte, l_farbe, f_farbe);
	if markiert then zeichne_marken(DC);
	//	alter_wert := breite_wert;
	if s_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_s);
	if e_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_e);
end;{Zeichnen}

procedure TPfeil.Loeschen(DC: HDC);
var
	breite_wert: Integer;
	richtung: Real48;
begin{Loeschen}
	if not sichtbar then exit;

	if (linienmuster <> ps_null) and (liniendicke <> 0) then temp_linienmuster := ps_solid
	else temp_linienmuster := ps_null;
	{&SB102: neu}
	temp_liniendicke := liniendicke;

	{  breite_wert := round(max_breite*breite_f);}
	breite_wert := editierbreite;
	zeichne_pfeil(DC, startpos, endpos, breite_wert, laenge, dreh_mitte, f_weiss, f_weiss);
	if markiert then loesche_marken(DC);
	alter_wert := breite_wert;
end;{Loeschen}

procedure TPfeil.zeichne_animation(DC: HDC);
var
	puffer1, puffer2: Tpoint;
	breite_wert, Code: Integer;
	Var_wert: Real48;
begin
	if not sichtbar then exit;

	if liniendicke = 0 then temp_linienmuster := ps_null
	else temp_linienmuster := linienmuster;{&SB122: neu}
	temp_liniendicke := liniendicke;

	puffer1 := startpos;{Neue Koordinaten sichern}
	puffer2 := endpos;
	startpos := puffer_start;{alte Koordinaten aufnehmen}
	endpos := puffer_end;
	if not ((s_s^.st.typ = fixiert) and (e_s^.st.typ = fixiert)) then
	begin
		if not pakmaform.global_zwischenspeichern then {&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
			if not (Stempeln and stempel_ein_glob) then zeichne_pfeil(DC, startpos, endpos, alter_wert, laenge, dreh_mitte, f_weiss, f_weiss);
		startpos := puffer1;{Neue Koordinaten aufnehmen}
		endpos := puffer2;
		if breite.zeiger_auf_wert = NIL then
		begin
			val(breite.Name, Var_wert, Code);
			if breite.Name = '[ konstant ]=1' then var_wert := 1;
			breite_wert := round(breite_f * Var_wert * lauf_faktor);
			//			 breite_wert := round(breite_f*lauf_faktor);
		end
		else breite_wert := round(breite_f * Real48(breite.zeiger_auf_wert^) * lauf_faktor);
		alter_wert := breite_wert;
		zeichne_pfeil(DC, startpos, endpos, breite_wert, laenge, dreh_mitte, l_farbe, f_farbe);
	end
	else
	begin
		if breite.zeiger_auf_wert = NIL then
		begin
			val(breite.Name, Var_wert, Code);
			if breite.Name = '[ konstant ]=1' then var_wert := 1;
			breite_wert := round(breite_f * var_wert * lauf_faktor);
		end
		else breite_wert := round(breite_f * Real48(breite.zeiger_auf_wert^) * lauf_faktor);
		zeichne_pfeil(DC, startpos, endpos, breite_wert, laenge, dreh_mitte, l_farbe, f_farbe);
	end;
end;


procedure TPfeil.beleg_bereich(var bereich: Trect);
var
	bereich2: hrgn;
	breite_wert: Real48;
begin
	{ breite_wert := round(max_breite*breite_f);}
	breite_wert := editierbreite;
	bereich2 := GetPfeilRegion(startpos, endpos, dreh_mitte, breite_wert, laenge);
	getrgnbox(bereich2, bereich);
	deleteobject(bereich2);
end;



function TPfeil.Punkt_innerhalb(DC: HDC; Punkt: Tpoint): Byte;
var
	bereich: hrgn;
	br, breite_wert: Real48;
begin
	{breite_wert := round(30*breite_f);}
	breite_wert := editierbreite;
	punkt_innerhalb := 255;
	br := breite_wert;
	if br < 1 then br := 1;
	bereich := GetPfeilRegion(startpos, endpos, dreh_mitte, br, laenge);
	if ptinregion(bereich, punkt.x, punkt.y) then
	begin
		markiert := True;
		if not (markiert) then loesche_marken(DC);
		punkt_innerhalb := 0;
		zeichnen(DC);
	end;
	deleteobject(bereich);
end;

(*FUNCTION TPfeil.Eigenschaften(Ap:tform) : boolean;
var i:integer;
		tempstring:string;
begin
 eigenschaften := false;
	d_breitpfeil.cid_vek_x.items.clear;
	d_breitpfeil.cid_vek_y.items.clear;
	d_breitpfeil.cid_breite_bez.items.clear;
	if e_s^.st.xbez<>'*' then d_breitpfeil.cid_vek_x.items.add(e_s^.st.xbez);
	if e_s^.st.ybez<>'*' then d_breitpfeil.cid_vek_y.items.add(e_s^.st.ybez);
	if breite.name<>'*' then d_breitpfeil.cid_breite_bez.items.add(breite.name);
		 for i:=1 to Variable_MaxAnzahl do
		 begin
		 tempstring := VarlistFeld^.varName[i];     {&CK3:Feldname geÑndert(3x)}
		 if VarlistFeld^.Dimension[i]>1 then tempstring:=VarlistFeld^.Get_IndexList_by_Varname(tempstring);{Indexstring anhÑngen}
		 if tempstring <> '' then
			 begin
				 if isnewitem(d_breitpfeil.cid_vek_x,tempstring) then d_breitpfeil.cid_vek_x.items.add(tempstring);
					if isnewitem(d_breitpfeil.cid_vek_y,tempstring) then d_breitpfeil.cid_vek_y.items.add(tempstring);
				 if isnewitem(d_breitpfeil.cid_breite_bez,tempstring) then d_breitpfeil.cid_breite_bez.items.add(tempstring);
			 end;
		 end;
	if isnewitem(d_breitpfeil.cid_vek_x,konstant) then d_breitpfeil.cid_vek_x.items.add(konstant);
	if isnewitem(d_breitpfeil.cid_vek_y,konstant) then d_breitpfeil.cid_vek_y.items.add(konstant);
	if isnewitem(d_breitpfeil.cid_breite_bez,konstant) then d_breitpfeil.cid_breite_bez.items.add(konstant);
	d_breitpfeil.cid_vek_x.itemindex:=getitemnr(d_breitpfeil.cid_vek_x,konstant);
	d_breitpfeil.cid_vek_y.itemindex:=getitemnr(d_breitpfeil.cid_vek_y,konstant);
	d_breitpfeil.cid_breite_bez.itemindex:=getitemnr(d_breitpfeil.cid_breite_bez,konstant);
	d_breitpfeil.eid_vek_fx.text:='1';
	d_breitpfeil.eid_vek_fy.text:='1';
	d_breitpfeil.eid_breite_f.text:='1';
	d_breitpfeil.eid_laenge.text:='70';
	d_breitpfeil.eid_pfeil_editierbreite.text:=stri(editierbreite+0);

	 d_breitpfeil.rid_dreh_anf.checked:=true;
	 if e_s^.st.xbez <> '*' then    {Vorbelegung nˆtig}
	 begin
		 d_breitpfeil.cid_vek_x.itemindex:=0;
		 d_breitpfeil.cid_vek_y.itemindex:=0;
		 d_breitpfeil.cid_breite_bez.itemindex:=0;
		 d_breitpfeil.eid_vek_fx.text:=strr(e_s^.st.f_xb,2);
		 d_breitpfeil.eid_vek_fy.text:=strr(e_s^.st.f_yb,2);
		 d_breitpfeil.eid_breite_f.text:=strr(breite_f,2);
		 d_breitpfeil.eid_laenge.text:=stri(round(laenge));
		 if dreh_mitte then d_breitpfeil.rid_dreh_mitte.checked:=true
		 else d_breitpfeil.rid_dreh_anf.checked:=true;
	 end;
 if d_breitpfeil.showmodal=mrok then
	 begin
	 eigenschaften := true;
	 e_s^.st.xbez:=d_breitpfeil.cid_vek_x.text;
	 e_s^.st.f_xb:=valr(d_breitpfeil.eid_vek_fx.text);
	 e_s^.st.ybez:=d_breitpfeil.cid_vek_y.text;
		E_S^.ST.F_yB :=valr(d_breitpfeil.eid_vek_fy.text);
		E_S^.ST.Typ := Absolut;
	 breite.name := d_breitpfeil.cid_breite_bez.text;
	 breite_f := valr(d_breitpfeil.eid_breite_f.text);
	 editierbreite:=round(valr(d_breitpfeil.eid_pfeil_editierbreite.text));
		if editierbreite<0 then editierbreite:=0;
	 if editierbreite>1000 then editierbreite:=1000;
	 dreh_mitte := d_breitpfeil.rid_dreh_mitte.checked;
	 laenge := round(valr(d_breitpfeil.eid_laenge.text));
	 end;
end;*)


procedure TPfeil.Berechne_absolut;
begin{berechne_absolut}
	if berechnend then exit;
	berechnend := True;
(*	puffer_start := startpos;
	puffer_end   := endpos;*)

	if (s_s^.st.typ = relativ) then s_s^.bild_k(startpos)
	else if (s_s^.st.typ = absolut) then
	begin
		if not s_s.st.null_noch_setzen and (s_s.st.ref_index <> -1) then if s_s.st.ref_index <> tgedit(fparent).liste.indexof(@self) then
			begin
				pelement(tgedit(fparent).liste.items[s_s.st.ref_index]).berechne_absolut;
				pelement(tgedit(fparent).liste.items[s_s.st.ref_index]).berechne_referenziert;
				pelement(tgedit(fparent).liste.items[s_s.st.ref_index]).berechne_mitlaufen;
				pelement(tgedit(fparent).liste.items[s_s.st.ref_index]).selbstbezug_berechnen;
			end;
		s_s^.bild_k(startpos);
	end;
	berechnend := False;
end;{berechne_absolut}

procedure TPfeil.Berechne_referenziert;
begin{berechne_referenziert}
	if berechnend then exit;
	berechnend := True;
	if (s_s^.st.typ = referenz) then
	begin
		if (s_s.st.ref_index <> -1) then if s_s.st.ref_index <> tgedit(fparent).liste.indexof(@self) then
			begin
				pelement(tgedit(fparent).liste.items[s_s.st.ref_index]).berechne_absolut;
				pelement(tgedit(fparent).liste.items[s_s.st.ref_index]).berechne_referenziert;
				pelement(tgedit(fparent).liste.items[s_s.st.ref_index]).berechne_mitlaufen;
				pelement(tgedit(fparent).liste.items[s_s.st.ref_index]).selbstbezug_berechnen;
			end;
		s_s^.bild_k(startpos);
	end;

	{Koordinaten des Endpunkts berechnen:}
	{&ms1}
{Koordinaten des Endpunkts berechnen: Dehnungsfaktor wird kurzzeitig um
	 den Faktor 100 erhˆht, um eine grˆﬂere Genauigkeit zu erreichen}
	{   if (e_s^.st.f_xb <>  0) and (e_s^.st.f_yb <> 0) then}
	begin
		e_s^.st.f_xb := e_s^.st.f_xb * 100;
		e_s^.st.f_yb := e_s^.st.f_yb * 100;
	end;

	e_s^.bild_k(endpos);

	{Die Erhˆhung durch den Faktor wird wieder zur¸ckgenommen:}
	{  if (e_s^.st.f_xb <>  0) and (e_s^.st.f_yb <> 0) then}
	begin
		e_s^.st.f_xb := e_s^.st.f_xb / 100;
		e_s^.st.f_yb := e_s^.st.f_yb / 100;
	end;

	if e_s^.st.f_x = 0 then endpos.x := puffer_end.x
	else endpos.x := startpos.x + endpos.x;

	if e_s^.st.f_y = 0 then endpos.y := puffer_end.y
	else endpos.y := startpos.y + endpos.y;
	berechnend := False;
end;{berechne_referenziert}

procedure TPfeil.Berechne_mitlaufen;
begin{berechne_mitlaufen}
end;{berechne_mitlaufen}

procedure TPfeil.Zeigerinit;
var
	d: TIndexArray;
begin
	inherited zeigerinit;
	{     breite.name := inhalt^.brbez;                 }
	breite.nummer := Feld^.Get_VarNr(breite.Name);
	{     Feld^.Indexstring_to_array(breite.name,d);}
	breite.zeiger_auf_wert := Feld^.Zeiger_auf_ArrayValue_by_Name(breite.Name);
	{    breite.zeiger_auf_wert:=Feld^.Zeiger_auf_ArrayValue(breite.nummer,d);}
end;


{%PK neu}
procedure TPfeil.Element_Kopieren(var P: PElement);
var
	Elem: PPfeil;
begin
	Elem := new(PPfeil, Init(startpos, endpos, l_farbe, f_farbe, True, fparent));
	inherited Element_Kopieren(PElement(Elem));
	Elem^.Laenge := Laenge;
	Elem^.breite_f := breite_f;
	Elem^.editierbreite := editierbreite;
	Elem^.breite.Name := breite.Name;
	Elem^.dreh_mitte := dreh_mitte;
	//Elem^.e_s^.st.typ:=absolut;
	P := Elem;
end;

procedure tpfeil.resetposition;
begin
	tElement.resetposition;
	alter_wert := editierbreite;
end;

procedure tpfeil.resetLoaded;
begin
	tElement.resetLoaded;
	alter_wert := editierbreite;
end;


{ ******************* }
{ *    TPfeilNeu    * }
{ ******************* }

constructor TPfeilNeu.INIT(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);
begin
	Telement.INIT(Position1, Position2, lfarb, ffarb, markiert_, nparent);
	typ := ed_pfeilNeu;
	FesteLaenge := True;
	Laenge := 70;
	breite_f := 1;
	breite.Name := '*';
	dreh_mitte := False;
	Editierbreite := 20;
	alter_wert := 20;
	in_hintergrund_zeichnen := False;
end;

procedure TPfeilNeu.AusgabeInit;
var
	maxwert, minwert: Real48;
	dum_s: shortstring;
	dum_i: Word;
begin
	Telement.ausgabeinit;
	if loaddata(breite.Name, dum_i, dum_s, minwert, maxwert) then
	begin
		if maxwert < abs(minwert) then maxwert := abs(minwert);
		lauf_faktor := max_breite / maxwert;
	end
	else;
	lauf_faktor := 1;
end;

procedure TPfeilNeu.Zeichnen(DC: HDC);
var
	breite_wert: Integer;
	richtung: Real48;
begin{Zeichen}
	if not sichtbar then exit;

	if liniendicke = 0 then temp_linienmuster := ps_null
	else temp_linienmuster := linienmuster;{&SB102: neu}
	temp_liniendicke := liniendicke;

	{  breite_wert := round(max_breite*breite_f);}
	//	breite_wert := editierbreite;
	zeichne_pfeilNeu(DC, startpos, endpos, alter_wert, laenge, FesteLaenge, dreh_mitte, l_farbe, f_farbe);
	if markiert then zeichne_marken(DC);
	//	alter_wert := breite_wert;
	if s_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_s);
	if e_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_e);
end;{Zeichnen}

procedure TPfeilNeu.Loeschen(DC: HDC);
var
	breite_wert: Integer;
	richtung: Real48;
begin{Loeschen}
	if not sichtbar then exit;

	if (linienmuster <> ps_null) and (liniendicke <> 0) then temp_linienmuster := ps_solid
	else temp_linienmuster := ps_null;
	{&SB102: neu}
	temp_liniendicke := liniendicke;

	{  breite_wert := round(max_breite*breite_f);}
	breite_wert := editierbreite;
	zeichne_pfeilNeu(DC, startpos, endpos, breite_wert, laenge, FesteLaenge, dreh_mitte, f_weiss, f_weiss);
	if markiert then loesche_marken(DC);
	alter_wert := breite_wert;
end;{Loeschen}

procedure TPfeilNeu.zeichne_animation(DC: HDC);
var
	puffer1, puffer2: Tpoint;
	breite_wert, Code: Integer;
	Var_wert: Real48;
begin
	if not sichtbar then exit;

	if liniendicke = 0 then temp_linienmuster := ps_null
	else temp_linienmuster := linienmuster;{&SB122: neu}
	temp_liniendicke := liniendicke;

	puffer1 := startpos;{Neue Koordinaten sichern}
	puffer2 := endpos;
	startpos := puffer_start;{alte Koordinaten aufnehmen}
	endpos := puffer_end;
	if not ((s_s^.st.typ = fixiert) and (e_s^.st.typ = fixiert)) then
	begin
		if not pakmaform.global_zwischenspeichern then {&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
			if not (Stempeln and stempel_ein_glob) then zeichne_pfeilNeu(DC, startpos, endpos, alter_wert, laenge, FesteLaenge, dreh_mitte, f_weiss, f_weiss);
		startpos := puffer1;{Neue Koordinaten aufnehmen}
		endpos := puffer2;
		if breite.zeiger_auf_wert = NIL then
		begin
			val(breite.Name, Var_wert, Code);
			if breite.Name = '[ konstant ]=1' then var_wert := 1;
			breite_wert := round(breite_f * Var_wert * lauf_faktor);
			//			 breite_wert := round(breite_f*lauf_faktor);
		end
		else breite_wert := round(breite_f * Real48(breite.zeiger_auf_wert^) * lauf_faktor);
		alter_wert := breite_wert;
		zeichne_pfeilNeu(DC, startpos, endpos, breite_wert, laenge, FesteLaenge, dreh_mitte, l_farbe, f_farbe);
	end
	else
	begin
		if breite.zeiger_auf_wert = NIL then
		begin
			val(breite.Name, Var_wert, Code);
			if breite.Name = '[ konstant ]=1' then var_wert := 1;
			breite_wert := round(breite_f * var_wert * lauf_faktor);
		end
		else breite_wert := round(breite_f * Real48(breite.zeiger_auf_wert^) * lauf_faktor);
		alter_wert := breite_wert;		
		zeichne_pfeilNeu(DC, startpos, endpos, breite_wert, laenge, FesteLaenge, dreh_mitte, l_farbe, f_farbe);
	end;
end;


procedure TPfeilNeu.beleg_bereich(var bereich: Trect);
var
	bereich2: hrgn;
	breite_wert: Real48;
begin
	{ breite_wert := round(max_breite*breite_f);}
	breite_wert := editierbreite;
	bereich2 := GetPfeilNeuRegion(startpos, endpos, dreh_mitte, breite_wert, laenge, FesteLaenge);
	getrgnbox(bereich2, bereich);
	deleteobject(bereich2);
end;



function TPfeilNeu.Punkt_innerhalb(DC: HDC; Punkt: Tpoint): Byte;
var
	bereich: hrgn;
	br, breite_wert: Real48;
begin
	{breite_wert := round(30*breite_f);}
	breite_wert := editierbreite;
	punkt_innerhalb := 255;
	br := breite_wert;
	if br < 1 then br := 1;
	bereich := GetPfeilNeuRegion(startpos, endpos, dreh_mitte, br, laenge, FesteLaenge);
	if ptinregion(bereich, punkt.x, punkt.y) then
	begin
		markiert := True;
		if not (markiert) then loesche_marken(DC);
		punkt_innerhalb := 0;
		zeichnen(DC);
	end;
	deleteobject(bereich);
end;

procedure TPfeilNeu.Zeigerinit;
var
	d: TIndexArray;
begin
	inherited zeigerinit;
	{     breite.name := inhalt^.brbez;                 }
	breite.nummer := Feld^.Get_VarNr(breite.Name);
	{     Feld^.Indexstring_to_array(breite.name,d);}
	breite.zeiger_auf_wert := Feld^.Zeiger_auf_ArrayValue_by_Name(breite.Name);
	{    breite.zeiger_auf_wert:=Feld^.Zeiger_auf_ArrayValue(breite.nummer,d);}
end;


{%PK neu}
procedure TPfeilNeu.Element_Kopieren(var P: PElement);
var
	Elem: PPfeilNeu;
begin
	Elem := new(PPfeilNeu, Init(startpos, endpos, l_farbe, f_farbe, True, fparent));
	inherited Element_Kopieren(PElement(Elem));
	Elem^.FesteLaenge := FesteLaenge;
	Elem^.Laenge := Laenge;
	Elem^.breite_f := breite_f;
	Elem^.editierbreite := editierbreite;
	Elem^.breite.Name := breite.Name;
	Elem^.dreh_mitte := dreh_mitte;
	//Elem^.e_s^.st.typ:=absolut;
	P := Elem;
end;

procedure TPfeilNeu.resetposition;
begin
	tElement.resetposition;
	alter_wert := editierbreite;
end;

procedure TPfeilNeu.resetLoaded;
begin
	tElement.resetLoaded;
	alter_wert := editierbreite;
end;

{ ***************** }
{ *    TFeder     * }
{ ***************** }

constructor TFeder.INIT(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);
begin
	Telement.INIT(Position1, Position2, lfarb, ffarb, markiert_, nparent);
	typ := ed_feder;
	breite := 10;
	strichanzahl := 10;
end;

function TFeder.Punkt_innerhalb(DC: HDC; Punkt: Tpoint): Byte;
begin
	punkt_innerhalb := 255;
	begin
		if abstand_p_l(DC, startpos, endpos, punkt) < breite then
		begin
			markiert := True;
			if not (markiert) then loesche_marken(DC);
			punkt_innerhalb := 0;
			zeichnen(DC);
		end;
	end;
end;


procedure TFeder.Zeichnen(DC: HDC);
begin{Zeichen}
  if not sichtbar then exit;

  if liniendicke = 0 then temp_linienmuster := ps_null 
  else temp_linienmuster := linienmuster;{&SB102: neu}
  temp_liniendicke := liniendicke;

  zeichne_feder(DC, Startpos, endpos, breite, strichanzahl, l_farbe);
  if markiert then zeichne_marken(DC);
  if s_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_s);
  if e_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_e);
end;{Zeichnen}

procedure TFeder.Loeschen(DC: HDC);
begin{Loeschen}
  if not sichtbar then exit;

  if (linienmuster <> ps_null) and (liniendicke <> 0) then temp_linienmuster := ps_solid 
  else temp_linienmuster := ps_null;
  {&SB102: neu}
  temp_liniendicke := liniendicke;

  zeichne_feder(DC, startpos, endpos, breite, strichanzahl, f_weiss);
  if markiert then loesche_marken(DC);
end;{Loeschen}

{%PK neu}
procedure TFeder.Element_Kopieren(var P: PElement);
var 
  Elem: PFeder;
begin
  Elem := new(PFeder, Init(startpos, endpos, l_farbe, f_farbe, True, fparent));
  inherited Element_Kopieren(PElement(Elem));
  Elem^.breite := breite;
  Elem^.strichanzahl := strichanzahl;
  P := Elem;
end;


{%PK7 neues Element}
{ *************************** }
{ *    TWiderstandkette     * }
{ *************************** }

constructor TWiderstandkette.INIT(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);
begin
  Telement.INIT(Position1, Position2, lfarb, ffarb, markiert_, nparent);
  typ := ed_Widerstandkette;
  l_breite := 1;
  {     f_farbe  := f_schwarz;   }
  W_breite := 1;
  W_laenge := 50;
  W_anzahl := 3;
  W_auto := True;
  l_auto := True;
  W_laenge_auto := True;
  f_l := 1;
  zeiger_auf_anz := NIL;
end;

function TWiderstandkette.Punkt_innerhalb(DC: HDC; Punkt: Tpoint): Byte;
var 
  P1, W_posint: TPoint;
  in_Widerstand: Boolean;
  i: Integer;
begin
  punkt_innerhalb := 255;
  W_Posint.x := round(W_Pos.x);
  W_Posint.y := round(W_Pos.y);
  in_Widerstand := False;
  if (abstand_p_l(DC, startpos, endpos, punkt) <= 0.5 * w_breite + l_breite div 2) then
  begin
    for i := 1 to W_anzahl do
    begin
      p1.x := round(startpos.x + (i * 2 - 1) * W_Pos.x);
      p1.y := round(startpos.y + (i * 2 - 1) * W_Pos.y);
      if (abs(abstand_p_p(P1, punkt)) <=
        (sqrt(sqr(0.5 * W_breite) + sqr(0.5 * W_laenge))) + l_breite div 2) then in_Widerstand := True;
    end;
  end;
  begin
    if (abstand_p_l(DC, startpos, endpos, punkt) < l_breite + 1) or in_Widerstand then
    begin
      markiert := True;
      if not (markiert) then loesche_marken(DC);
      punkt_innerhalb := 0;
      zeichnen(DC);
    end;
  end;
end;


procedure TWiderstandkette.Get_autobreite;
var 
  W_platzx,
  W_platzy,
  W_platzr,
  W_lx,
  W_ly,
  W_lr: Real48;
  w_anzahl_ist_0: Boolean;
begin{Get_autobreite}
  {if w_auto or l_auto then}
  if W_anzahl = 0 then
  begin
    w_anzahl_ist_0 := True;
    W_anzahl := 1;
  end
  else w_anzahl_ist_0 := False;

  W_lx := endpos.x - startpos.x;
  W_ly := endpos.y - startpos.y;
  W_lr := sqrt(sqr(W_lx) + sqr(W_ly));
  W_platzx := W_lx / W_anzahl;
  W_platzy := W_ly / W_anzahl;
  W_laenge := round(0.6666 * W_lr / W_anzahl);
  W_pos.x := 0.5 * W_platzx;
  if w_pos.x > 5e10 then w_pos.x := 0;
  W_pos.y := 0.5 * W_platzy;
  if w_pos.y > 5e10 then w_pos.y := 0;

{  if W_laenge_auto then
    begin
      W_laenge:=round(0.66*W_lr/W_anzahl);
      if W_laenge<1 then w_laenge:=1;
    end;}
  if w_auto then
  begin
    W_breite := round(0.35 * W_laenge);
    if W_breite < 2 then W_breite := 2;
  end;
  if l_auto then
  begin
    l_breite := round(1 / 2 * sqrt(W_breite));
    if l_breite < 1 then l_breite := 1;
  end;
  W_laenge := round(W_laenge * f_l);
  if w_anzahl_ist_0 then w_anzahl := 0;
end;{Get_autobreite}

procedure TWiderstandkette.Zeichnen(DC: HDC);
begin{Zeichen}
  if not sichtbar then exit;

  temp_linienmuster := ps_solid;{&SB102: neu}
  temp_liniendicke := l_breite;

  get_autobreite;
  zeichne_Widerstandkette(DC, startpos, endpos, l_breite, W_breite, W_laenge, W_anzahl,
    W_pos.x, W_Pos.y, l_farbe, f_farbe);
  if markiert then zeichne_marken(DC);
  if s_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_s);
  if e_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_e);
end;{Zeichnen}

procedure TWiderstandkette.Loeschen(DC: HDC);
begin{Loeschen}
  if not sichtbar then exit;

  if (linienmuster <> ps_null) and (liniendicke <> 0) then temp_linienmuster := ps_solid 
  else temp_linienmuster := ps_null;
  {&SB102: neu}
  temp_liniendicke := l_breite + 1;

  zeichne_Widerstandkette(DC, startpos, endpos, l_breite, W_breite, W_laenge, W_anzahl,
    W_pos.x, W_Pos.y, f_weiss, f_weiss);
  if markiert then loesche_marken(DC);
end;{Loeschen}

{%PK neu}
procedure TWiderstandkette.Element_Kopieren(var P: PElement);
var 
  Elem: PWiderstandkette;
begin
  Elem := new(PWiderstandkette, Init(startpos, endpos, l_farbe, f_farbe, True, fparent));
  inherited Element_Kopieren(PElement(Elem));
  Elem^.l_breite := l_breite;
  Elem^.W_breite := W_breite;
  Elem^.W_laenge := W_laenge;
  Elem^.W_anzahl := W_anzahl;
  Elem^.W_auto := W_auto;
  Elem^.l_auto := l_auto;
  Elem^.W_laenge_auto := W_laenge_auto;
  Elem^.f_l := f_l;
  P := Elem;
end;

procedure twiderstandkette.zeigerinit;
var 
  komp, IndNr: Byte;
  i, Var_num, pz: Integer;
  gef: Boolean;
  dims, d2: TIndexArray;
  function GetIndexNr(Var_bez: String): Integer;
  var 
    i, j, p, pn, indexNr: Integer;
  begin
    p := pos('[', Var_bez);
    if p = 0 then GetIndexNr := 0
    else
    begin
      Delete(Var_bez, 1,p);
      Var_bez := gross(Var_bez);
{          for i:= length(Var_bez) downto 1 do
              if not(Var_bez[i] in ['0'..'9',',',']','[','N']) then Var_bez[i]:='0';}
      {              if Var_bez[i] in ['A'..'M','O'..'Z'] then delete(Var_bez,i,1);}

      indexNr := 0;
      pn := pos('N', Var_bez);
      if pn > 0 then
      begin
        j := 1;
        while (j <= 10) and (indexNr = 0) do
          begin
            pn := pos('N', Var_bez);
          p := pos(',', Var_bez);
          if (pn > p) and (p > 0) then
          begin
            j := j + 1;
            Delete(VAr_bez, 1,p);
          end
          else indexNr := j;
        end;
      end;
      GetIndexNr := indexNr;
    end;
  end;
begin
  telement.zeigerinit;
  Var_num := 0;
  gef := False;
  repeat
    inc(Var_num);
    if (gross(trim(NurVarName(Feld^.VarName[Var_num]))) = gross(NurVarName(w_Anzahlbez))) and (gross(NurVarName(w_anzahlbez)) <> '') then
    begin
      {e_s^.st.zeiger_y := Var_num;    }
      gef := True;
      {%PK4}
      IndNr := GetIndexNr(w_Anzahlbez);
      Feld^.Indexstring_to_Array(w_Anzahlbez, dims);
      Feld^.Get_Indexlist_by_Varnum(Var_num, d2);
      if (IndNr > 0) then dims[IndNr] := d2[IndNr];
      zeiger_auf_anz := Feld^.Zeiger_Auf_ArrayValue(Var_num, dims);
      {}
    end;
  until gef or (Var_num >= Variable_MaxAnzahl);
	if not (gef) then
  begin{e_s^.st.zeiger_y := 0;}
    Zeiger_auf_anz := NIL;
  end;
end;

procedure twiderstandkette.berechne_absolut;
begin
  telement.berechne_absolut;
  if zeiger_auf_anz <> NIL then w_anzahl := round(Real48(Zeiger_auf_anz^));
  if w_anzahl < 0 then w_anzahl := 0;
  if w_anzahl > 250 then w_anzahl := 250;
end;

procedure twiderstandkette.ausgabeinit;
begin
  telement.ausgabeinit;
  w_anzahl_alt := w_anzahl;
end;

procedure twiderstandkette.resetposition;
begin
  telement.resetposition;
  w_anzahl := w_anzahl_alt;
end;

{**********************}
{*    TBildauswahl    *}
{**********************}

{ ***************** }
{ *    Tbitmap    * }
{ ***************** }

constructor tbitmapx.INIT(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);
var
	dc: hdc;
begin
	Telement.INIT(Position1, Position2, lfarb, ffarb, markiert_, nparent);
	typ := ed_bitmap;
	bildnr := 1;

	horizontal_gespiegelt := False;{&SB12: neu}
	vertikal_gespiegelt := False;

	bild := tbitmap.Create;
	maske_erstellen;
end;

destructor tbitmapx.DONE;
begin
  bild.Free;
	telement.done;
end;

{&ms3}

procedure tbitmapx.maske_erstellen;
var
	px, py: Word;
	pcolor: TcoloR;
	TempBitmap: TBitmap;
begin
	breite := bitmapbreite[bildnr];
	hoehe := bitmaphoehe[bildnr];
	bild.loadfromresourcename(hinstance, PBitmaps[bildnr]);
	TempBitmap := TBitmap.Create;
	TempBitmap.Width := Breite;
	TempBitmap.Height := Hoehe;
	if horizontal_gespiegelt then
	begin
		TempBitmap.canvas.draw(0,0,bild);
		for px := 0 to breite - 1 do for py := 0 to hoehe - 1 do
			begin
				pcolor := TempBitmap.canvas.pixels[px, py];
				bild.canvas.pixels[breite - px - 1,py] := pcolor;
			end;
	end;
	if vertikal_gespiegelt then
	begin
		TempBitmap.canvas.draw(0,0,bild);
		for px := 0 to breite - 1 do for py := 0 to hoehe - 1 do
			begin
				pcolor := TempBitmap.canvas.pixels[px, py];
				bild.canvas.pixels[px, hoehe - py - 1] := pcolor;
			end;
	end;
	TempBitmap.Free;
end;

function tbitmapx.In_marke(Punkt: TPoint; var marke: PPoint; var op: TOperation; var Versatz: PPoint): Boolean;
var
	quadrat: Trect;
begin{in_marke}
	in_marke := False;
	if markiert then
	begin{Pr¸fung}
		markenrechteck(startpos.x, startpos.y, quadrat);{ Rechteck um den Startpunkt erzeugen }
		if innerhalb_p(@Punkt, @quadrat) then
		begin{startpunkt}
			startp_alt := startpos;
			marke := @startpos;
      In_marke := True;
      op := all;
      s_markiert := True;
      e_markiert := False;
    end;{startpunkt}
  end{Pr¸fung}
end;{in_marke}


procedure tbitmapx.Zeichnen(DC: HDC);
begin{Zeichen}
	if not sichtbar then exit;

	zeichne_bitmap(DC, startpos, bildnr, True, @self);
	endpos.x := startpos.x + breite;
	endpos.y := startpos.y + hoehe;
	if markiert then zeichne_marken(DC);
	if s_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_s);
	if e_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_e);
end;{Zeichnen}

procedure tbitmapx.Loeschen(DC: HDC);
begin{Loeschen}
	if not sichtbar then exit;

	zeichne_bitmap(DC, startpos, bildnr, False, @self);
	if markiert then loesche_marken(DC);
end;{Loeschen}

{%PK neu}
procedure tbitmapx.Element_Kopieren(var P: PElement);
var
	Elem: Pbitmapx;
begin
	Elem := new(Pbitmapx, Init(startpos, endpos, l_farbe, f_farbe, True, fparent));
	inherited Element_Kopieren(PElement(Elem));
	Elem^.bildnr := bildnr;

	elem^.horizontal_gespiegelt := horizontal_gespiegelt;{&SB104: neu}
	elem^.vertikal_gespiegelt := vertikal_gespiegelt;
	elem^.maske_Erstellen;

	P := Elem;
end;


{ ***************** }
{ *    Tkreis     * }
{ ***************** }

constructor Tkreis.INIT(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);
begin
  Telement.INIT(Position1, Position2, lfarb, ffarb, markiert_, nparent);
  typ := ed_kreis;
end;

procedure Tkreis.Zeichnen(DC: HDC);
begin{Zeichen}
  if not sichtbar then exit;

  if liniendicke = 0 then temp_linienmuster := ps_null 
  else temp_linienmuster := linienmuster;{&SB102: neu}
  temp_liniendicke := liniendicke;

  zeichne_kreis(DC, startpos, endpos, l_farbe, f_farbe);
  if markiert then zeichne_marken(DC);
  if s_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_s);
	if e_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_e);
end;{Zeichnen}

procedure Tkreis.Loeschen(DC: HDC);
begin{Loeschen}
  if not sichtbar then exit;

  if (linienmuster <> ps_null) and (liniendicke <> 0) then temp_linienmuster := ps_solid 
  else temp_linienmuster := ps_null;
  {&SB102: neu}
  temp_liniendicke := liniendicke;

  zeichne_kreis(DC, startpos, endpos, f_weiss, f_weiss);
  if markiert then loesche_marken(DC);
end;{Loeschen}

function TKreis.Punkt_innerhalb(DC: HDC; Punkt: Tpoint): Byte;
var
  r: Integer;
begin
  Punkt_innerhalb := 255;
  r := round(abstand_p_p(startpos, endpos));
  if abstand_p_p(startpos, Punkt) <= r then
  begin
    punkt_innerhalb := 0;
    markiert := True;
    zeichnen(DC);
  end;
end;

procedure TKreis.beleg_bereich(var bereich: Trect);
var 
  r: Integer;
begin
  r := round(abstand_p_p(startpos, endpos));
  rechteck(startpos.x - r, startpos.y - r, startpos.x + r, startpos.y + r, bereich);
end;

{%PK neu}
procedure TKreis.Element_Kopieren(var P: PElement);
var 
  Elem: PKreis;
begin
  Elem := new(PKreis, Init(startpos, endpos, l_farbe, f_farbe, True, fparent));
  inherited Element_Kopieren(PElement(Elem));
  P := Elem;
end;

{ ***************** }
{ *    TUhr       * }
{ ***************** }

constructor TUhr.INIT(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);
begin
  Telement.INIT(Position1, Position2, lfarb, ffarb, markiert_, nparent);
  typ := ed_uhr;
	radius := round(abstand_p_p(position1, position2));
  e_s^.st.xbez := '*';
  in_hintergrund_zeichnen := False;
end;

procedure TUhr.Zeichnen(DC: HDC);
var
	anteil: real48;
begin{Zeichen}
  if not sichtbar then exit;

  if liniendicke = 0 then temp_linienmuster := ps_null
  else temp_linienmuster := linienmuster;{&SB102: neu}
  temp_liniendicke := liniendicke;

  zeichne_Uhr(DC, Startpos, endpos, l_farbe, f_farbe, radius);
  if markiert then zeichne_marken(DC);
  if s_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_s);
  if e_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_e);
end;{Zeichnen}

procedure TUhr.Loeschen(DC: HDC);
var
  alterstift,
  stift: Hpen;
  anteil: real48;
begin{Loeschen}
  if not sichtbar then exit;

  if (linienmuster <> ps_null) and (liniendicke <> 0) then temp_linienmuster := ps_solid 
  else temp_linienmuster := ps_null;
  {&SB102: neu}
  temp_liniendicke := liniendicke;

  zeichne_uhr(DC, startpos, endpos, f_weiss, f_weiss, radius);
  if markiert then loesche_marken(DC);
end;{Loeschen}


function TUhr.Punkt_innerhalb(DC: HDC; Punkt: Tpoint): Byte;
var 
  r: Integer;
begin
  Punkt_innerhalb := 255;
  r := round(abstand_p_p(startpos, endpos));
  if abstand_p_p(startpos, Punkt) <= r then
  begin
    punkt_innerhalb := 0;
    markiert := True;
    zeichnen(DC);
  end;
end;

procedure TUhr.beleg_bereich(var bereich: Trect);
var 
  r: Integer;
begin
  r := round(abstand_p_p(startpos, endpos));
  rechteck(startpos.x - r, startpos.y - r, startpos.x + r, startpos.y + r, bereich);
end;


(*FUNCTION TUhr.Eigenschaften(Ap:tform) : boolean;
var line,varname,tempstring : string;
    _str : array [0..entry] of char;
    source : textfile;
    c : word;
    i : integer;
begin
 Eigenschaften := false;

 d_uhr.cid_uhr_t.items.clear;
 if e_s^.st.xbez<>'*' then d_uhr.cid_uhr_t.items.add(e_s^.st.xbez);

   { Jetzt werden die bekannten Variablen in Combobox geschrieben : }
   for i:=1 to Variable_MaxAnzahl do
     begin
     tempstring := VarlistFeld^.varName[i];     {&CK3:Feldname geÑndert(3x)}
		 if VarlistFeld^.Dimension[i]>1 then tempstring:=VarlistFeld^.Get_IndexList_by_Varname(tempstring);{Indexstring anhÑngen}
		 if tempstring <> '' then if isnewitem(d_uhr.cid_uhr_t,tempstring) then d_uhr.cid_uhr_t.items.add(tempstring);
     end;

 d_uhr.cid_uhr_t.itemindex:=0;
 d_uhr.eid_uhr_f.text:='60';
 if e_s^.st.xbez<>'*' then
 begin
   d_uhr.eid_uhr_f.text:=stri(round(e_s^.st.f_x));
 end;

 if d_uhr.showmodal=mrok then
	 begin
		 eigenschaften := true;
		 e_s^.st.xbez := d_uhr.cid_uhr_t.text;
		 e_s^.st.f_x  := round(valr(d_uhr.eid_uhr_f.text));
		 e_s^.st.typ  := absolut;
	 end;
end;*)

procedure TUhr.Berechne_absolut;
begin{berechne_absolut}
  if berechnend then exit;
  berechnend := True;
(*	puffer_start := startpos;
	puffer_end   := endpos;*)

  if (s_s^.st.typ = relativ) then s_s^.bild_k(startpos)
  else if (s_s^.st.typ = absolut) then
  begin
    if not s_s.st.null_noch_setzen and (s_s.st.ref_index <> -1) then if s_s.st.ref_index <> tgedit(fparent).liste.indexof(@self) then
      begin
        pelement(tgedit(fparent).liste.items[s_s.st.ref_index]).berechne_absolut;
        pelement(tgedit(fparent).liste.items[s_s.st.ref_index]).berechne_referenziert;
				pelement(tgedit(fparent).liste.items[s_s.st.ref_index]).berechne_mitlaufen;
        pelement(tgedit(fparent).liste.items[s_s.st.ref_index]).selbstbezug_berechnen;
      end;
    s_s^.bild_k(startpos);
  end;
  berechnend := False;
end;{berechne_absolut}

procedure TUhr.Berechne_referenziert;
begin{berechne_referenziert}
  if berechnend then exit;
  berechnend := True;
  if (s_s^.st.typ = referenz) then
  begin
    if (s_s.st.ref_index <> -1) then if s_s.st.ref_index <> tgedit(fparent).liste.indexof(@self) then
      begin
        pelement(tgedit(fparent).liste.items[s_s.st.ref_index]).berechne_absolut;
        pelement(tgedit(fparent).liste.items[s_s.st.ref_index]).berechne_referenziert;
        pelement(tgedit(fparent).liste.items[s_s.st.ref_index]).berechne_mitlaufen;
        pelement(tgedit(fparent).liste.items[s_s.st.ref_index]).selbstbezug_berechnen;
      end;
    s_s^.bild_k(startpos);
  end;

  e_s^.bild_uhr(radius, endpos);
  endpos.x := startpos.x + endpos.x;
  endpos.y := startpos.y + endpos.y;
  berechnend := False;
end;{berechne_referenziert}

procedure TUhr.Berechne_mitlaufen;
begin{berechne_mitlaufen}
end;{berechne_mitlaufen}

{PROCEDURE TUhr.Zeigerinit;
begin
end;}

{%PK neu}
procedure TUhr.Element_Kopieren(var P: PElement);
var 
  Elem: PUhr;
begin
  Elem := new(PUhr, Init(startpos, endpos, l_farbe, f_farbe, True, fparent));
  inherited Element_Kopieren(PElement(Elem));
  Elem^.radius := radius;
  Elem^.e_s^.st.xbez := e_s^.st.xbez;
  Elem^.e_s^.st.typ := absolut;
  P := Elem;
end;

{ ***************** }
{ *    TText      * }
{ ***************** }

constructor TText.INIT(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);
begin
	Telement.Init(Position1, Position2, lfarb, ffarb, markiert_, nparent);
	typ := ed_text;
	strpcopy(zeile, '');

	strpcopy(schriftart, 'Systemschrift');{&SB2: neu}
	strpcopy(schriftgroesse, '22');
	schriftgroessewert := 22;
	schrift_fett := False;
end;

{&ms2}

function Ttext.In_marke(Punkt: TPoint; var marke: PPoint; var op: TOperation; var Versatz: PPoint): Boolean;
var
	quadrat: Trect;
begin{in_marke}
	in_marke := False;
	if markiert then
	begin{Pr¸fung}
		markenrechteck(startpos.x, startpos.y, quadrat);{ Rechteck um den Startpunkt erzeugen }
		if innerhalb_p(@Punkt, @quadrat) then
		begin{startpunkt}
			startp_alt := startpos;
			marke := @startpos;
			In_marke := True;
			op := all;
			s_markiert := True;
			e_markiert := False;
		end;{startpunkt}
	end{Pr¸fung}
end;{in_marke}


procedure TText.Zeichnen(DC: HDC);{&SB2: Reihenfolge der Anweisungen ge‰ndert}
var
	textlaenge, textgroesse: Longint;
begin
	if not sichtbar then exit;

	textgroesse := zeichne_text_pt(DC, startpos, zeile, l_farbe, schriftgroessewert, ta_left, schrift_fett);{&SB2: ge‰ndert}

	textlaenge := textgroesse mod textbreite_div;{&SB2: ge‰ndert}
	endpos.x := startpos.x + textlaenge;
	endpos.y := startpos.y + schriftgroessewert;{&SB2: ge‰ndert}
	if markiert then zeichne_marken(DC);
	if s_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_s);
	if e_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_e);
end;

procedure TText.Loeschen(DC: HDC);
begin
	if not sichtbar then exit;

	zeichne_text_pt(DC, startpos, zeile, f_weiss, schriftgroessewert, ta_left, schrift_fett);
	if markiert then loesche_marken(DC);
end;

{%PK neu}
procedure TText.Element_Kopieren(var P: PElement);
var
	Elem: PText;
begin
	Elem := new(PText, Init(startpos, endpos, l_farbe, f_farbe, True, fparent));
	inherited Element_Kopieren(PElement(Elem));
	Elem^.zeile := zeile;

	elem^.schriftart := schriftart;{&SB2: neu}
	elem^.schriftgroesse := schriftgroesse;
	elem^.schriftgroessewert := schriftgroessewert;
	elem^.schrift_fett := schrift_fett;

	P := Elem;
end;

{**********************}
{*       TSkala       *}
{**********************}

constructor TSkala.INIT(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);
begin
	TElement.Init(Position1, Position2, lfarb, ffarb, markiert_, nparent);
	typ := ed_skala;
	ReferenzName := '';
	ReferenzPunkt := StartP;
	Referenz := nil;
	RichtungX := True;
	StrichAbstand := 0;
	in_hintergrund_zeichnen := False;
	SchriftHoehe := 16;
	EinheitPositionObenLinks := True;
	NullZeichnen := False;
	UnterteilungMehrZeichnen := False;
	SkalierungFest := False;
end;

{&ms2}

procedure TSkala.Zeichnen(DC: HDC);{&SB2: Reihenfolge der Anweisungen ge‰ndert}
var
	stift, alterstift: hpen;
	Recht: Trect;
	null, Zaehler, KleinstePosition, GroesstePosition, UnterteilungMehr, TextBreite: Integer;
	KleinsterWert, GroessterWert, StrichExponent: extended;
	buf: array[0..255] of char;

	function GetExponent(min, max: Real48): Integer;
	var
		maxd: Real48;
		c: longint;
	begin
		maxd := Math.max(abs(min), abs(max));
		c := 0;
		if maxd <> 0 then
		begin
			if maxd < 10 then
			while maxd <= 10 do
			begin
				dec(c);
				maxd := maxd * 10;
			end
			else
			while maxd >= 1000 do
			begin
				inc(c);
				maxd := maxd / 10;
			end;
		end;
		GetExponent := c;
	end;

	procedure AdjustExponent;
	begin
		if Exponent = 0 then
		begin
			ExponentString := '';
			ExponentFaktor := 1;
			ExponentStellen := 0;
		end
		else
			if Exponent = 1 then
			begin
				if Math.Max(Abs(KleinsterWert), Abs(GroessterWert)) < 10 then
				begin
					ExponentString := '';
					ExponentFaktor := 10;
					ExponentStellen := 0;
				end
				else
				begin
					ExponentString := '*10';
					ExponentFaktor := 1;
					ExponentStellen := 0;
				end;
			end
			else
				if Exponent = -1 then
				begin
					if Math.Max(Abs(KleinsterWert), Abs(GroessterWert)) > 1 then
					begin
						ExponentString := '';
						ExponentFaktor := 0.1;
						if TempStrichAbstand > 1 then ExponentStellen := 0 else ExponentStellen := 1;
					end
					else
					begin
						ExponentString := '*0.1';
						ExponentFaktor := 1;
						ExponentStellen := 0;
					end;
				end
				else
				begin
					ExponentString := '*10e'+Stri(Exponent);
					ExponentFaktor := 1;
					ExponentStellen := 0;
				end;
	end;

begin
	if not sichtbar then exit;

	if Referenz <> nil then
	begin
		rechteck(startpos.x, startpos.y, endpos.x, endpos.y, Recht);
		if liniendicke = 0 then stift := createpen(ps_null, 1,l_farbe){&SB122: ge‰ndert}
		else stift := createpen(linienmuster, liniendicke, l_farbe);
		alterstift := selectobject(DC, stift);
		if Referenz.Ref_Pol then
		begin

		end
		else
		begin
			if RichtungX then
			begin
				selectobject(DC, alterstift);
				deleteobject(Stift);
				stift := createpen(ps_solid, 1, l_farbe);
				alterstift := selectobject(DC, stift);

				if ReferenzNull <> nil then null := ReferenzNull.x
				else null := Referenz.null.x;
				if Referenz.f_xb <> 0 then
				begin
					KleinsterWert := (Recht.Left - null) / Referenz.f_xb;
					GroessterWert := (Recht.Right - null) / Referenz.f_xb;
					if NullZeichnen and Pakmaform.Projektlauf then
					begin
						if KleinsterWert > 0 then KleinsterWert := 0;
						if GroessterWert < 0 then GroessterWert := 0;
					end;
					if not SkalierungFest then
					begin
						Exponent := GetExponent(KleinsterWert, GroessterWert);
						TempStrichAbstand := Math.Max(StrichAbstand, 1 / Referenz.f_xb * 0.4);
						if StrichAbstand = 0 then
						begin
							TempStrichAbstand := Math.Max(StrichAbstand, 1 / Referenz.f_xb * 40);
							StrichExponent := Round(Log10(TempStrichAbstand));
							TempStrichAbstand := TempStrichAbstand / Power(10, StrichExponent);
							if TempStrichAbstand < 1 then
							begin
								StrichExponent := StrichExponent - 1;
								TempStrichAbstand := TempStrichAbstand * 10;
							end;
							if Round(TempStrichAbstand) <= 1 then TempStrichabstand := 1
							else if Round(TempStrichAbstand) <= 2 then TempStrichabstand := 2
								else if Round(TempStrichAbstand) <= 5 then TempStrichabstand := 5
									else TempStrichabstand := 10;
							TempStrichAbstand := TempStrichAbstand * Power(10, StrichExponent);
						end;
					end;
					if KleinsterWert < 0 then KleinstePosition := Trunc(KleinsterWert / TempStrichAbstand)
					else KleinstePosition := RoundUp(KleinsterWert, TempStrichAbstand);
					if (endpos.x < startpos.x) and Pakmaform.Projektlauf then Dec(KleinstePosition);
					if GroessterWert < 0 then GroesstePosition := RoundUp(GroessterWert, TempStrichAbstand)
					else GroesstePosition := Trunc(GroessterWert / TempStrichAbstand);
					if (endpos.x > startpos.x) and Pakmaform.Projektlauf then Inc(GroesstePosition);
					if hKern = 0 then	AdjustExponent
					else if not SkalierungFest then
					begin
						SkalierungFest := True;
						AdjustExponent;
					end;
					if UnterteilungMehrZeichnen and Pakmaform.Projektlauf then UnterteilungMehr := 1 else UnterteilungMehr := 0;
					moveto(DC, Math.Min(Round(null + KleinsterWert * Referenz.f_xb), Round(null + (KleinstePosition - UnterteilungMehr) * TempStrichAbstand * Referenz.f_xb)), (Recht.Bottom - Recht.Top) div 2 + Recht.Top);
					lineto(DC, Math.Max(Round(null + GroessterWert * Referenz.f_xb), Round(null + (GroesstePosition + UnterteilungMehr) * TempStrichAbstand * Referenz.f_xb)), (Recht.Bottom - Recht.Top) div 2 + Recht.Top);
					for Zaehler := KleinstePosition - UnterteilungMehr to GroesstePosition + UnterteilungMehr do
					begin
						moveto(DC, Round(null + Zaehler * TempStrichAbstand * Referenz.f_xb), (Recht.Bottom - Recht.Top) div 2 + Recht.Top - 5);
						lineto(DC, Round(null + Zaehler * TempStrichAbstand * Referenz.f_xb), (Recht.Bottom - Recht.Top) div 2 + Recht.Top + 5);
						strpcopy(buf, strr(Zaehler * TempStrichAbstand / Power(10, Exponent) * ExponentFaktor, ExponentStellen));
						zeichne_text_pt(DC, Point(Round(null + Zaehler * TempStrichAbstand * Referenz.f_xb), (Recht.Bottom - Recht.Top) div 2 + Recht.Top + 10), buf, l_farbe, SchriftHoehe, ta_center, false);
					end;
					if EinheitPositionObenLinks then
					begin
						strpcopy(buf, ExponentString);
						TextBreite := zeichne_text_pt(DC, Point(Recht.Right, (Recht.Bottom - Recht.Top) div 2 + Recht.Top - 25), buf, l_farbe, SchriftHoehe, ta_right, false);
						strpcopy(buf, Trim(EinheitX));
						zeichne_text_pt(DC, Point(Recht.Right - TextBreite, (Recht.Bottom - Recht.Top) div 2 + Recht.Top - 25), buf, l_farbe, SchriftHoehe, ta_right, true);
					end
					else
					begin
						strpcopy(buf, ExponentString);
						TextBreite := zeichne_text_pt(DC, Point(Recht.Right, (Recht.Bottom - Recht.Top) div 2 + Recht.Top + 25), buf, l_farbe, SchriftHoehe, ta_right, false);
						strpcopy(buf, Trim(EinheitX));
						zeichne_text_pt(DC, Point(Recht.Right - TextBreite, (Recht.Bottom - Recht.Top) div 2 + Recht.Top + 25), buf, l_farbe, SchriftHoehe, ta_right, true);
					end;
				end
				else
				begin
					moveto(DC, Recht.Left, (Recht.Bottom - Recht.Top) div 2 + Recht.Top);
					lineto(DC, Recht.Right, (Recht.Bottom - Recht.Top) div 2 + Recht.Top);
				end;
			end
			else
			begin
				selectobject(DC, alterstift);
				deleteobject(Stift);
				stift := createpen(ps_solid, 1, l_farbe);
				alterstift := selectobject(DC, stift);

				if ReferenzNull <> nil then null := ReferenzNull.y
				else null := Referenz.null.y;
				if Referenz.f_yb <> 0 then
				begin
					KleinsterWert := (Recht.Top - null) / Referenz.f_yb;
					GroessterWert := (Recht.Bottom - null) / Referenz.f_yb;
					if NullZeichnen and Pakmaform.Projektlauf then
					begin
						if KleinsterWert > 0 then KleinsterWert := 0;
						if GroessterWert < 0 then GroessterWert := 0;
					end;
					if not SkalierungFest then
					begin
						Exponent := GetExponent(KleinsterWert, GroessterWert);
						TempStrichAbstand := Math.Max(StrichAbstand, 1 / Referenz.f_yb * 0.3);
						if StrichAbstand = 0 then
						begin
							TempStrichAbstand := Math.Max(StrichAbstand, 1 / Referenz.f_yb * 30);
							StrichExponent := Round(Log10(TempStrichAbstand));
							TempStrichAbstand := TempStrichAbstand / Power(10, StrichExponent);
							if TempStrichAbstand < 1 then
							begin
								StrichExponent := StrichExponent - 1;
								TempStrichAbstand := TempStrichAbstand * 10;
							end;
							if Round(TempStrichAbstand) <= 1 then TempStrichabstand := 1
							else if Round(TempStrichAbstand) <= 2 then TempStrichabstand := 2
								else if Round(TempStrichAbstand) <= 5 then TempStrichabstand := 5
									else TempStrichabstand := 10;
							TempStrichAbstand := TempStrichAbstand * Power(10, StrichExponent);
						end;
					end;
					if KleinsterWert < 0 then KleinstePosition := Trunc(KleinsterWert / TempStrichAbstand)
					else KleinstePosition := RoundUp(KleinsterWert, TempStrichAbstand);
					if (endpos.y < startpos.y) and Pakmaform.Projektlauf then Dec(KleinstePosition);
					if GroessterWert < 0 then GroesstePosition := RoundUp(GroessterWert, TempStrichAbstand)
					else GroesstePosition := Trunc(GroessterWert / TempStrichAbstand);
					if (endpos.y > startpos.y) and Pakmaform.Projektlauf then Inc(GroesstePosition);
					if hKern = 0 then	AdjustExponent
					else if not SkalierungFest then
					begin
						SkalierungFest := True;
						AdjustExponent;
					end;
					if UnterteilungMehrZeichnen and Pakmaform.Projektlauf then UnterteilungMehr := 1 else UnterteilungMehr := 0;
					moveto(DC, (Recht.Right - Recht.Left) div 2 + Recht.Left, Math.Min(Round(null + KleinsterWert * Referenz.f_yb), Round(null + (KleinstePosition - UnterteilungMehr) * TempStrichAbstand * Referenz.f_yb)));
					lineto(DC, (Recht.Right - Recht.Left) div 2 + Recht.Left, Math.Max(Round(null + GroessterWert * Referenz.f_yb), Round(null + (GroesstePosition + UnterteilungMehr) * TempStrichAbstand * Referenz.f_yb)));
					for Zaehler := KleinstePosition - UnterteilungMehr to GroesstePosition + UnterteilungMehr do
					begin
						moveto(DC, (Recht.Right - Recht.Left) div 2 + Recht.Left - 5, Round(null + Zaehler * TempStrichAbstand * Referenz.f_yb));
						lineto(DC, (Recht.Right - Recht.Left) div 2 + Recht.Left + 5, Round(null + Zaehler * TempStrichAbstand * Referenz.f_yb));
						strpcopy(buf, strr(- Zaehler * TempStrichAbstand / Power(10, Exponent) * ExponentFaktor, ExponentStellen));
						zeichne_text_pt(DC, Point((Recht.Right - Recht.Left) div 2 + Recht.Left + 10, Round(null + Zaehler * TempStrichAbstand * Referenz.f_yb) - SchriftHoehe div 2), buf, l_farbe, SchriftHoehe, ta_left, false);
					end;
					if EinheitPositionObenLinks then
					begin
						strpcopy(buf, ExponentString);
						TextBreite := zeichne_text_pt(DC, Point((Recht.Right - Recht.Left) div 2 + Recht.Left - 10, Recht.Top), buf, l_farbe, Schrifthoehe, ta_right, false);
						strpcopy(buf, Trim(EinheitY));
						zeichne_text_pt(DC, Point((Recht.Right - Recht.Left) div 2 + Recht.Left - 10  - TextBreite, Recht.Top), buf, l_farbe, Schrifthoehe, ta_right, true);
					end
					else
					begin
						strpcopy(buf, Trim(EinheitY));
						TextBreite := zeichne_text_pt(DC, Point((Recht.Right - Recht.Left) div 2 + Recht.Left + 30, Recht.Top), buf, l_farbe, Schrifthoehe, ta_left, true);
						strpcopy(buf, ExponentString);
						zeichne_text_pt(DC, Point((Recht.Right - Recht.Left) div 2 + Recht.Left + 30 + TextBreite, Recht.Top), buf, l_farbe, Schrifthoehe, ta_left, false);
					end;
				end
				else
				begin
					moveto(DC, (Recht.Right - Recht.Left) div 2 + Recht.Left, Recht.Top);
					lineto(DC, (Recht.Right - Recht.Left) div 2 + Recht.Left, Recht.Bottom);
				end;
			end;
		end;
		selectobject(DC, alterstift);
		deleteobject(Stift);
	end;

	if markiert then zeichne_marken(DC);
	if s_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_s);
	if e_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_e);
end;

procedure TSkala.Loeschen(DC: HDC);
var
	stift, alterstift: hpen;
	pinsel, alterpinsel: hbrush;
	lopin: TLogbrush;
	recht: Trect;
begin
	if not sichtbar then exit;
	rechteck(startpos.x, startpos.y, endpos.x, endpos.y, recht);
	lopin.lbcolor := clWhite;
	lopin.lbstyle := bs_solid;{&SB102: ge‰ndert}
	pinsel := createbrushindirect(lopin);
	stift := createpen(ps_solid, 1,clWhite);
	alterstift := selectobject(DC, stift);
	alterpinsel := selectobject(DC, Pinsel);
	rectangle(DC, recht.left - 25, recht.top - 25, recht.right + 25, recht.bottom + 25);
	selectobject(DC, alterpinsel);
	selectobject(DC, alterstift);
	deleteobject(Stift);
	deleteobject(pinsel);
	if markiert then loesche_marken(DC);
end;

procedure TSkala.Zeichne_Marken(DC: HDC);
var
	stift, alterstift: hpen;
	pinsel, alterpinsel: hbrush;
	lopin: TLogbrush;
	recht: Trect;
begin
	if not sichtbar then exit;
	rechteck(startpos.x, startpos.y, endpos.x, endpos.y, recht);
	lopin.lbstyle := bs_null;{&SB102: ge‰ndert}
	pinsel := createbrushindirect(lopin);
	if referenz <> nil then	stift := createpen(ps_dot, 1, clSilver)
	else stift := createpen(ps_dot, 1, clRed);

	alterstift := selectobject(DC, stift);
	alterpinsel := selectobject(DC, Pinsel);

	rectangle(DC, recht.left, recht.top, recht.right, recht.bottom);

	selectobject(DC, alterpinsel);
	selectobject(DC, alterstift);
	deleteobject(Stift);
	deleteobject(pinsel);
	TElement.Zeichne_Marken(DC);
end;

procedure TSkala.Loesche_marken(DC: HDC);
var
	stift, alterstift: hpen;
	pinsel, alterpinsel: hbrush;
	lopin: TLogbrush;
	recht: Trect;
begin
	if not sichtbar then exit;
	rechteck(startpos.x, startpos.y, endpos.x, endpos.y, recht);
	lopin.lbstyle := bs_null;{&SB102: ge‰ndert}
	pinsel := createbrushindirect(lopin);
	stift := createpen(ps_dot, 1, clwhite);

	alterstift := selectobject(DC, stift);
	alterpinsel := selectobject(DC, Pinsel);

	rectangle(DC, recht.left, recht.top, recht.right, recht.bottom);

	selectobject(DC, alterpinsel);
	selectobject(DC, alterstift);
	deleteobject(Stift);
	deleteobject(pinsel);
	TElement.Loesche_Marken(DC);
end;

procedure TSkala.BerechneSkala;
var Zaehler: Integer;
		ziel: PElement;
		n: word;
		min, max: Real48;
begin
	Referenz := nil;
	ReferenzNull := nil;
	EinheitX := '';
	EinheitY := '';
	for Zaehler := 0 to TGEdit(FParent).Liste.Count - 1 do if PElement(TGEdit(FParent).Liste.Items[Zaehler]).Name = ReferenzName then
	begin
		PElement(TGEdit(FParent).Liste.Items[Zaehler]).Skalierung_festlegen;
		case ReferenzPunkt of
			StartP: if PElement(TGEdit(FParent).Liste.Items[Zaehler]).s_s.st.Typ = Absolut then
			begin
				Referenz := @PElement(TGEdit(FParent).Liste.Items[Zaehler]).s_s.st;
				if PElement(TGEdit(FParent).Liste.Items[Zaehler]).s_s^.st.ref_index <> -1 then
				begin
					ziel := pelement(TGEdit(FParent).liste^.items^[PElement(TGEdit(FParent).Liste.Items[Zaehler]).s_s^.st.ref_index]);
					ziel^.setze_referenz_2(PElement(TGEdit(FParent).Liste.Items[Zaehler]).s_s^.st.ref_punkt, ReferenzNull);
				end
				else if Referenz.Null_Noch_Setzen then ReferenzNull := @PElement(TGEdit(FParent).Liste.Items[Zaehler]).startpos;
			end;
			EndP: if PElement(TGEdit(FParent).Liste.Items[Zaehler]).e_s.st.Typ = Absolut then
			begin
				Referenz := @PElement(TGEdit(FParent).Liste.Items[Zaehler]).e_s.st;
				if PElement(TGEdit(FParent).Liste.Items[Zaehler]).e_s^.st.ref_index <> -1 then
				begin
					ziel := pelement(TGEdit(FParent).liste^.items^[PElement(TGEdit(FParent).Liste.Items[Zaehler]).e_s^.st.ref_index]);
					ziel^.setze_referenz_2(PElement(TGEdit(FParent).Liste.Items[Zaehler]).e_s^.st.ref_punkt, ReferenzNull);
				end
				else if Referenz.Null_Noch_Setzen then ReferenzNull := @PElement(TGEdit(FParent).Liste.Items[Zaehler]).endpos;
			end;
			Reihe_EndP: if PElement(TGEdit(FParent).Liste.Items[Zaehler]).Typ = ed_Vektor_Reihe then
			begin
				if PVektor_Reihe(TGEdit(FParent).Liste.Items[Zaehler]).es_s.st.Typ = Absolut then
				begin
					Referenz := @PVektor_Reihe(TGEdit(FParent).Liste.Items[Zaehler]).es_s.st;
					if PVektor_Reihe(TGEdit(FParent).Liste.Items[Zaehler]).es_s^.st.ref_index <> -1 then
					begin
						ziel := pelement(TGEdit(FParent).liste^.items^[PVektor_Reihe(TGEdit(FParent).Liste.Items[Zaehler]).es_s^.st.ref_index]);
						ziel^.setze_referenz_2(PVektor_Reihe(TGEdit(FParent).Liste.Items[Zaehler]).es_s^.st.ref_punkt, ReferenzNull);
					end
					else if Referenz.Null_Noch_Setzen then ReferenzNull := @PVektor_Reihe(TGEdit(FParent).Liste.Items[Zaehler]).reihe_endpos;
				end
			end;
			else
			begin
				if PElement(TGEdit(FParent).Liste.Items[Zaehler]).e_s.st.Typ = Absolut then
				begin
					Referenz := @PElement(TGEdit(FParent).Liste.Items[Zaehler]).e_s.st;
					if PElement(TGEdit(FParent).Liste.Items[Zaehler]).e_s^.st.ref_index <> -1 then
					begin
						ziel := pelement(TGEdit(FParent).liste^.items^[PElement(TGEdit(FParent).Liste.Items[Zaehler]).e_s^.st.ref_index]);
						ziel^.setze_referenz_2(PElement(TGEdit(FParent).Liste.Items[Zaehler]).e_s^.st.ref_punkt, ReferenzNull);
					end
					else if Referenz.Null_Noch_Setzen then ReferenzNull := @PElement(TGEdit(FParent).Liste.Items[Zaehler]).endpos;
				end;
			end;
		end;
	end;
	if Referenz <> nil then
	begin
		loaddata(Referenz.xskal, n, EinheitX, min, max);
		if Trim(EinheitX) = '' then if Trim(Referenz.xskal) <> '*' then EinheitX := Referenz.xskal;
		loaddata(Referenz.yskal, n, EinheitY, min, max);
		if Trim(EinheitY) = '' then if Trim(Referenz.yskal) <> '*' then EinheitY := Referenz.yskal;
	end;
end;

function TSkala.Punkt_innerhalb(DC: HDC; Punkt: Tpoint): Byte;
var
	recht: Trect;
begin
	punkt_innerhalb := 255;
	rechteck(startpos.x, startpos.y, endpos.x, endpos.y, recht);
	if RichtungX then	rechteck(Recht.Left, (Recht.Bottom - Recht.Top) div 2 + Recht.Top - 5, Recht.Right, (Recht.Bottom - Recht.Top) div 2 + Recht.Top + 25, recht)
	else rechteck((Recht.Right - Recht.Left) div 2 + Recht.Left - 5, Recht.Top, (Recht.Right - Recht.Left) div 2 + Recht.Left + 10 + SchriftHoehe, Recht.Bottom, recht);
	if innerhalb_p(@punkt, @recht) then
	begin
		startp_alt := startpos;
		endp_alt := endpos;
		punkt_innerhalb := 0;
		if not (Markiert) then zeichne_marken(DC);
		markiert := True;
	end;
end;

procedure TSkala.Element_Kopieren(var P: PElement);
var
	Elem: PSkala;
begin
	Elem := new(PSkala, Init(startpos, endpos, l_farbe, f_farbe, True, fparent));
	inherited Element_Kopieren(PElement(Elem));

	Elem.ReferenzName := ReferenzName;
	Elem.ReferenzPunkt := ReferenzPunkt;
	Elem.RichtungX := RichtungX;
	Elem.StrichAbstand := StrichAbstand;
	Elem.EinheitPositionObenLinks := EinheitPositionObenLinks;
	Elem.NullZeichnen := NullZeichnen;
	Elem.UnterteilungMehrZeichnen := UnterteilungMehrZeichnen;
	Elem.BerechneSkala;

	P := Elem;
end;

procedure TSkala.ResetPosition;
begin
	SkalierungFest := False;
	TElement.ResetPosition;
end;

{**********************}
{*    TBasisAusgabe   *}
{**********************}


procedure TBasisAusgabe.Zeichne_marken(DC: HDC);
var
	farbe: TcoloR;
begin{Zeichne_marken}
	farbe := clltgray;
	if ((tgedit(fparent).bezug_graphx <> -1) and (pelement(tgedit(fparent).liste.items[tgedit(fparent).bezug_graphx]) = @self)) and
		((tgedit(fparent).bezug_graphy <> -1) and (pelement(tgedit(fparent).liste.items[tgedit(fparent).bezug_graphy]) = @self)) then farbe := claqua;
	if ((tgedit(fparent).bezug_graphx <> -1) and (pelement(tgedit(fparent).liste.items[tgedit(fparent).bezug_graphx]) = @self)) and
		not ((tgedit(fparent).bezug_graphy <> -1) and (pelement(tgedit(fparent).liste.items[tgedit(fparent).bezug_graphy]) = @self)) then farbe := clblue;
	if not ((tgedit(fparent).bezug_graphx <> -1) and (pelement(tgedit(fparent).liste.items[tgedit(fparent).bezug_graphx]) = @self)) and (tgedit(fparent).bezug_graphy <> -1) and
		((pelement(tgedit(fparent).liste.items[tgedit(fparent).bezug_graphy]) = @self)) then farbe := cllime;
	Zeichne_Rahmen(DC, startpos.x, startpos.y, endpos.x, endpos.y, 1,farbe);
  zeichne_elementname(dc);
end;{Zeichne_marken}

procedure TBasisAusgabe.Loesche_marken(DC: HDC);
begin{Loesche_marken}
  Zeichne_Rahmen(DC, startpos.x, startpos.y, endpos.x, endpos.y, 0,clltgray);
end;{Loesche_marken}

procedure TBasisAusgabe.Zeichne_Animation(DC: HDC);
begin{Zeichne_Animation}
	if not sichtbar then exit;
	zeichnen(DC);
end;{Zeichne_Animation}

function TBasisAusgabe.In_marke(Punkt: TPoint; var marke: PPoint; var op: TOperation;
  var Versatz: PPoint): Boolean;
var 
  quadrat: Trect;
begin{In_marke}
  in_marke := False;
	if markiert then
  begin{Pr¸fung}
    endp_alt := endpos;
    startp_alt := startpos;
    {******* Neue Pr¸fung}
		case pruefe_bereich(Punkt, startpos.x, startpos.y, endpos.x, endpos.y) of
      nichts:
      begin
			end;
      in_o:
      begin
        in_marke := True;
				marke := @startpos;
        op := ver;
      end;
      in_u:
      begin
				in_marke := True;
        marke := @endpos;
        op := ver;
      end;
      in_l:
      begin
        in_marke := True;
        marke := @startpos;
        op := hor;
      end;
      in_r:
			begin
        in_marke := True;
        marke := @endpos;
        op := hor;
      end;
      in_lo:
      begin
        in_marke := True;
				marke := @startpos;
        op := all;
      end;
      in_ro:
      begin
        in_marke := True;
        op := aro;
      end;
      in_lu:
      begin
        in_marke := True;
        op := alu;
      end;
      in_ru:
      begin
        in_marke := True;
        marke := @endpos;
        op := all;
      end;
		end;
	end{Pr¸fung}
end;{In_marke}

function TBasisAusgabe.GetPopupMenu: HMenu;
var
  Neumenu: HMenu;
begin{GetPopupMenu}
  Neumenu := createpopupmenu;
	insertmenu(Neumenu, 0,mf_bycommand, id_km_NachVorne, {$ifdef fra}'en &avant'
    {$else}{$ifdef usa}'in &front'
    {$else}'Nach &vorne'{$endif}{$endif});
  insertmenu(Neumenu, 0,mf_bycommand, id_km_NachHinten, {$ifdef fra}'en &arriËre'
    {$else}{$ifdef usa}'&behind'
    {$else}'Nach &hinten'{$endif}{$endif});
  insertmenu(Neumenu, 0,mf_bycommand, id_km_eigenschaften, {$ifdef fra}'&CaractÈristiques'
    {$else}{$ifdef usa}'&Attributes'
    {$else}'&Eigenschaften'{$endif}{$endif});

  GetPopupMenu := Neumenu;
end;{GetPopupMenu}

procedure TBasisAusgabe.Zeichnen_v(DC: HDC);
begin{Zeichnen_v}
  Invert_Rectangle(DC, Startpos, endpos);
end;{Zeichnen_v}

procedure TBasisAusgabe.Loeschen_v(DC: HDC);
begin{loeschen_v}
	Invert_Rectangle(DC, Startpos, endpos);
end;{loesche}

procedure TBasisAusgabe.Verschiebe_cursor(DC: HDC; dx, dy: Integer; var posi_1, posi_2: TPoint; Shift: Boolean);
begin
	if Shift then
	begin
		endpos.x := endpos.x + dx;
		endpos.y := endpos.y + dy;
	end
	else inherited;
end;

{**********************}
{*    Grossanzeige    *}
{**********************}

constructor TGrossanzeige.INIT(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);
begin
	if lfarb = f_weiss then lfarb := f_schwarz;
	Telement.Init(Position1, Position2, lfarb, ffarb, markiert_, nparent);
	typ := ed_Grossanzeige;
	eigen.feldgroesse := 5;
	eigen.nachkomma := 2;
	eigen.formatTyp := BezZahl;
  strcopy(eigen.einheit, '');
  strcopy(eigen.kommentar, '');
  Stift := createFontIndirect(FontRec);{&CK4: Zeile eingefÅgt}
  eigen.variable := '*';
	in_hintergrund_zeichnen := False;
end;

destructor TGrossanzeige.Done;{&CK5:neue Methode}
begin
	DeleteObject(Stift);
  TElement.done;
end;

function TGrossanzeige.Eigenschaften(Ap: TForm): Boolean;
var
  i: Integer;
  tempstring, line: String;
  Source: textfile;
begin
	Pakmaform.AusschneidenFenster := nil;
  if Pakmaform.VerschiebenListe <> nil then Dispose(Pakmaform.VerschiebenListe, Done);
	Pakmaform.VerschiebenListe := nil;
  Eigenschaften := False;
  dlg_grossanzeige.cid_ge_varliste.items.Clear;
(*	 for i:=1 to Variable_MaxAnzahl do
		 begin
		 tempstring := VarlistFeld^.varName[i];     {&CK3:Feldname geÑndert(3x)}
		 if varlistFeld^.Dimension[i]>1 then tempstring:=varlistFeld^.Get_IndexList_by_Varname(tempstring);{Indexstring anhÑngen}
		 if tempstring <> '' then if isnewitem(dlg_grossanzeige.cid_ge_varliste,tempstring) then dlg_grossanzeige.cid_ge_varliste.items.add(tempstring);
		 end;*)
	assignfile(Source, range_wrkfile);
  {$I-} reset(Source);{$I+}
  if ioresult = 0 then
  begin
    readln(Source, line);
		while not EOF(Source) do
    begin
      readln(Source, line);
			dlg_grossanzeige.cid_ge_varliste.items.add(getonlyvarname(COPY(line, 1,entry)));
		end;
		closefile(Source);
	end;
	if dlg_grossanzeige.cid_ge_varliste.Items.IndexOf(getonlyvarname(eigen.variable)) >= 0 then dlg_grossanzeige.cid_ge_varliste.Text := GetOnlyVarArray(eigen.variable)
	else dlg_grossanzeige.cid_ge_varliste.Text :=
			'[ konstant ]=1';

(*	if eigen.variable<>'*' then
	begin
		if dlg_grossanzeige.cid_ge_varliste.items.indexof(getonlyvarname(trim(eigen.variable)))=-1 then dlg_grossanzeige.cid_ge_varliste.itemindex:=0
		else dlg_grossanzeige.cid_ge_varliste.text:=trim(eigen.variable)
	end
	else dlg_grossanzeige.cid_ge_varliste.itemindex:=0;*)

	dlg_grossanzeige.eid_gr_feldgr.Text := stri(eigen.feldgroesse);
	dlg_grossanzeige.eid_gr_nachk.Text := stri(eigen.nachkomma);
	dlg_grossanzeige.eid_gr_einheit.Text := strpas(eigen.einheit);
	dlg_grossanzeige.eid_gr_komm.Text := strpas(eigen.kommentar);
	dlg_grossanzeige.cid_farbe.items.Clear;
	setfarbe(dlg_grossanzeige.cid_farbe, l_farbe);

	if eigen.Formattyp = NurZahl then dlg_grossanzeige.rid_gr_nurzahl.Checked := True
	else dlg_grossanzeige.rid_gr_zuweis.Checked := True;

	dlg_grossanzeige.ename.Text := Name;
	dlg_grossanzeige.element := @self;

	if dlg_grossanzeige.showmodal = mrOk then
	begin
		Name := dlg_grossanzeige.ename.Text;
		if dlg_grossanzeige.cid_ge_varliste.Text = '[ konstant ]=1' then strpcopy(eigen.variable, '')
		else strpcopy(eigen.variable, dlg_grossanzeige.cid_ge_varliste.Text);
		eigen.feldgroesse := round(valr(dlg_grossanzeige.eid_gr_feldgr.Text));
		eigen.nachkomma := round(valr(dlg_grossanzeige.eid_gr_nachk.Text));
		strpcopy(eigen.einheit, dlg_grossanzeige.eid_gr_einheit.Text);
		strpcopy(eigen.kommentar, dlg_grossanzeige.eid_gr_komm.Text);
		if dlg_grossanzeige.rid_gr_nurzahl.Checked then eigen.formattyp := nurzahl
		else eigen.formattyp := bezzahl;
		l_farbe := getfarbe(dlg_grossanzeige.cid_farbe.ItemIndex);

		aus_var.Name := strpas(eigen.variable);
		aus_var.Name := trim(aus_var.Name);
		aus_var.nummer := varnum(aus_var.Name);
		eigenschaften := True;
	end;
end;

procedure TGrossanzeige.Zeichnen(DC: HDC);

var
	br: Integer;
	minwert, maxwert: Real48;
	dum_s: shortstring;
	dum_i: Word;
	alt_feldgroesse: Byte;
begin
	if not sichtbar then Exit;
	alt_feldgroesse := eigen.feldgroesse;{&SB59: neu}

	if projektstart_abfrage then zeichne_zahl(DC, startpos, endpos, 0,l_farbe, br, eigen, fontrec, zahlpos){&SB64: neu}
	else
	begin
		maxwert := abs(Feld^.Arrayvalue_by_name(aus_var.Name));
		if maxwert <> 0 then
		begin
			maxwert := ln(maxwert) / ln(10);
			if eigen.nachkomma = 0 then eigen.feldgroesse := trunc(maxwert) + 1
			else eigen.feldgroesse := maximum(0,trunc(maxwert)) + eigen.nachkomma + 2;
			eigen.feldgroesse := maximum(eigen.feldgroesse, alt_feldgroesse);
		end;
{if loaddata( aus_var.name,dum_i,dum_s,minwert,maxwert) THEN
	BEGIN
		if maxwert < abs(minwert) then maxwert := abs(minwert);
		maxwert := ln(maxwert)/ln(10);
		if maxwert < 1 then maxwert := 1;
		eigen.feldgroesse := round(maxwert)+eigen.nachkomma+2;
	END
	ELSE
	eigen.feldgroesse := 7;} {&SB59: ausgeklammert}

{ zeichne_zahl(DC,startpos,endpos,varvalue[aus_var.nummer],
								l_farbe,br,eigen,fontrec,zahlpos);}
		zeichne_zahl(DC, startpos, endpos, Feld^.Arrayvalue_by_name(aus_var.Name),
			l_farbe, br, eigen, fontrec, zahlpos);
	end;

	endpos.x := startpos.x + br;
	verhaeltnis := (endpos.y - startpos.y) / br;
	if markiert then zeichne_marken(DC);

	eigen.feldgroesse := alt_feldgroesse;{&SB59: neu}
	if s_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_s);
	if e_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_e);
end;

procedure TGrossanzeige.Loeschen(DC: HDC);

var 
  breite: Integer;
	minwert, maxwert: Real48;
	dum_s: shortstring;
	dum_i: Word;
	alt_feldgroesse: Byte;
begin
	if not sichtbar then Exit;
	alt_feldgroesse := eigen.feldgroesse;{&SB59: neu}

  if projektstart_abfrage then zeichne_zahl(DC, startpos, endpos, 0,f_weiss, breite, eigen, fontrec, zahlpos){&SB65: neu}
  else
  begin
    maxwert := abs(Feld^.Arrayvalue_by_name(aus_var.Name));
    if maxwert <> 0 then
    begin
      maxwert := ln(maxwert) / ln(10);
      if eigen.nachkomma = 0 then eigen.feldgroesse := trunc(maxwert) + 1
      else eigen.feldgroesse := trunc(maxwert) + eigen.nachkomma + 2;
      eigen.feldgroesse := maximum(eigen.feldgroesse, alt_feldgroesse);
    end;

{if loaddata( aus_var.name,dum_i,dum_s,minwert,maxwert) THEN
  BEGIN
    if maxwert < abs(minwert) then maxwert := abs(minwert);
    maxwert := ln(maxwert)/ln(10);
    if maxwert < 1 then maxwert := 1;
		eigen.feldgroesse := round(maxwert)+eigen.nachkomma+2;
  END
  ELSE
  eigen.feldgroesse := 7;} {&SB59: ausgeklammert}

    zeichne_zahl(DC, startpos, endpos, Feld^.Arrayvalue_by_name(aus_var.Name){varvalue[aus_var.nummer]},
      f_weiss, breite, eigen, fontrec, zahlpos);
  end;

  if markiert then loesche_marken(DC);

  eigen.feldgroesse := alt_feldgroesse;{&SB59: neu}
end;

procedure TGrossanzeige.zeichnen_v(DC: HDC);
begin{zeichnen_v}
  { verhaeltnis :=  (endpos.y-startpos.y) / (endpos.x - startpos.x);}
  endpos.y := trunc(verhaeltnis * (endpos.x - startpos.x) + startpos.y);
  TBasisausgabe.zeichnen_v(DC);
end;{zeichnen_v}


procedure TGrossanzeige.Zeichne_Animation(DC: HDC);
var
	alt_feldgroesse: Byte;
	maxwert: Real48;
begin
	if not sichtbar then exit;
	
  Zeichne_zahl_schnell(DC, Feld^.Arrayvalue_by_name(aus_var.Name){varvalue[aus_var.nummer]}, zahlpos,
    eigen, l_farbe, stift);
  {ƒnderung: Vorzeichen muﬂ evtl. gelˆscht werden}
end;

procedure TGrossanzeige.AusgabeInit;
begin{AusgabeInit}
  TElement.AusgabeInit;
  aus_var.nummer := varnum(aus_var.Name);
  DeleteObject(Stift);{&CK4: vor Neu-Erzeugung alten Stift lîschen}
  Stift := createFontIndirect(FontRec);
end;{AusgabeInit}

function TGrossanzeige.In_marke(Punkt: TPoint; var marke: PPoint; var op: TOperation;
  var Versatz: PPoint): Boolean;
begin{In_Marke}
  In_Marke := TBasisAusgabe.In_marke(Punkt, marke, op, Versatz);
  if (op = aro) then op := hor;
end;{In_Marke}

{%PK neu}
procedure TGrossanzeige.Element_Kopieren(var P: PElement);
var 
  Elem: PGrossanzeige;
begin
  Elem := new(PGrossanzeige, Init(startpos, endpos, l_farbe, f_farbe, True, fparent));
  inherited Element_Kopieren(PElement(Elem));
  Elem^.aus_var := aus_var;
  Elem^.eigen := eigen;
  Elem^.ZahlPos := ZahlPos;
  Elem^.Stift := Stift;
  Elem^.FontRec := FontRec;
  Elem^.verhaeltnis := verhaeltnis;

  P := Elem;
end;

{&CK10b: 3 Methoden fÅr neuen Objekttyp TScrollvar}

procedure TScrollvar.Init(AP: TForm; FP: PSchieber; ID, nX, nY, nW, nH: Integer; HBar: Boolean; SchieberTyp: Integer);
begin
  {  tscrollvar:=TScrollbar.create(ap);}
  tag := id;
  setbounds(nx, ny, nw, nh);
  fparent := fp;
{  min:=0;
  max:=fparent^.eigen.teilung;}
  if hbar then kind := sbhorizontal 
  else kind := sbvertical;
  {  alte_position:=position;}
  if Schiebertyp <> id_Schieber then 
  begin
		smallchange := 100;
    largechange := 100;
    Max := 1;
  end;
  Paint_Akt_Schieber := NIL;{&CK15b: Steuervariable fÅr PAINT-Routine}
  onchange := onchangeproc;
end;

procedure TScrollvar.onchangeproc(Sender: TObject);
var 
  pz: Longint;
begin
  {  setwindowpos(HKern,hwnd_top,0,0,0,0,swp_nosize);}
  if hkern = 0 then tgedit(parent).redraw(True);
  if not pakmaform.global_zwischenspeichern then fparent.loeschen(tgedit(parent).animations_dc);
  if pakmaform.getausgabennr(parent.handle) = pakmaform.topausgabe then for pz := 0 to pakmaform.ausgaben.Count - 1 do if tgedit(pakmaform.ausgaben.items[pz]).handle <> parent.handle then
        sendmessage(tgedit(pakmaform.ausgaben.items[pz]).handle, pm_aktualisiere_schieber, pakmaform.topausgabe, 0);
end;

{&CK11c: Methoden fÅr neuen Objekttyp}
constructor TSchieber.INIT(Position1, Position2: Tpoint;
  lfarb, ffarb: TcoloR; markiert_: Boolean; S_Typ: Integer; nparent: TForm; erstelle_scrollvar: Boolean);
begin
  Telement.Init(Position1, Position2, lfarb, ffarb, markiert_, nparent);
  typ := ed_Schieber;
  { ACHTUNG: GGf. énderungen auch im procedure LOAD vornehmen!}

  eigen.Schiebertyp := S_Typ;
	eigen.horizontal := True;
  eigen.linear := True;
  eigen.grund_0 := True;
  eigen.minwert := 0;
  eigen.maxwert := 10;
  eigen.Teilung := 100;
  strcopy(eigen.varname, '');
  strcopy(eigen.kommentar, '');
  strcopy(eigen.einheit, '');

  sx := Position1.X + 5;
  sy := Position1.Y + 15;
  sw := Position2.X - Position1.X - 10;
  sh := Position2.Y - Position1.Y - 42;
  LDist := 5;
  RDist := 5;
  if S_Typ = id_Schieber then Eigen.Teilung := 100
  else
  begin
    Eigen.Teilung := 1;
    eigen.maxwert := 1;
  end;
  if erstelle_scrollvar then
  begin
    S_Schieber := tScrollvar.Create(pakmaform);
    s_schieber.Init(FParent, @Self, 4111, sx, sy, sw, sh, True, S_typ);
    s_schieber.min := 0;
    s_Schieber.max := eigen.teilung;
		s_schieber.Visible := False;
    s_schieber.parent := tgedit(fparent);
  end
  else s_schieber := NIL;
  Position := 0;
  Stift := createFontIndirect(FontRec);

  schrifthoehe := 10;
  kommentar2 := '';
  linkestellung := '0';
  rechtestellung := '1';
  startschieber := False;
end;

destructor TSchieber.Done;{&CK5:neue Methode}
begin
  DeleteObject(Stift);

  if S_Schieber <> NIL then s_schieber.Free;{&SB29: ge‰ndert}

  { FParent^.SetupWindow;} {&SB42: ausgeklammert}
  TElement.done;
end;


function TSchieber.GetNewFont(pt: Integer; dick: Boolean): HFont;
var
  mylogfont: TLogfont;
begin
  with mylogfont do
  begin
    lfHeight := pt;
    lfWidth := 0;
    lfEscapement := 0;
    lfOrientation := 0;
    if dick then lfWeight := fw_bold{&CKs:flexibler}
    else lfWeight := fw_normal;
    lfItalic := 0;
    lfUnderline := 0;
    lfStrikeOut := 0;
    lfCharSet := ANSI_CharSet;
    lfOutPrecision := Out_Default_Precis;
    lfClipPrecision := Clip_Default_Precis;
    if lfHeight > 25 then lfQuality := Proof_Quality{&CKs:flexibler}
    else lfQuality := Default_Quality;
    lfPitchAndFamily := Variable_Pitch or ff_Swiss;
    StrCopy(@lfFaceName, 'Helv');
  end;
  GetNewFont := CreateFontIndirect(mylogfont);
end;


function TSchieber.Eigenschaften(Ap: TForm): Boolean;
var
  alte_richtg, isok: Boolean;
  w, h, t: Integer;
	Rect: TRect;
  bez: array[0..255] of Char;
begin
	Pakmaform.AusschneidenFenster := nil;
  if Pakmaform.VerschiebenListe <> nil then Dispose(Pakmaform.VerschiebenListe, Done);
  Pakmaform.VerschiebenListe := nil;
  ignore_defwnd := True;{&CK-}
  Eigenschaften := False;
  Alte_Richtg := eigen.horizontal;
  isok := False;

  if (Name = 'N/A') or (Name = '') then Name := pakmaform.getNewElementName(@self);
  case eigen.Schiebertyp of
    id_schieber:
    begin
      if eigen.horizontal then dlg_schieber.rid_hor.Checked := True
      else dlg_schieber.rid_vert.Checked := True;
      if eigen.linear then dlg_schieber.rid_linear.Checked := True
      else dlg_schieber.rid_logarith.Checked := True;
      dlg_schieber.eid_var.Text := eigen.varname;
      dlg_schieber.eid_gr_komm.Text := eigen.kommentar;
      dlg_schieber.eid_gr_komm2.Text := kommentar2;
      dlg_schieber.eid_gr_einheit.Text := eigen.einheit;
			dlg_schieber.eid_minwert.Text := realstr(eigen.minwert);
			dlg_schieber.eid_maxwert.Text := realstr(eigen.maxwert);
			dlg_schieber.eid_gd_scale_x.Text := stri(eigen.teilung);
			dlg_schieber.rstart.Checked := startschieber;
			dlg_schieber.rimmer.Checked := not startschieber;
			dlg_schieber.ename.Text := Name;
			dlg_schieber.element := @self;
			if dlg_schieber.showmodal = mrOk then
			begin
				eigen.horizontal := dlg_schieber.rid_hor.Checked;
				eigen.linear := dlg_schieber.rid_linear.Checked;
				strpcopy(eigen.varname, dlg_schieber.eid_var.Text);
				strpcopy(eigen.kommentar, dlg_schieber.eid_gr_komm.Text);
				strpcopy(kommentar2, dlg_schieber.eid_gr_komm2.Text);
				Name := dlg_schieber.ename.Text;
				strpcopy(eigen.einheit, dlg_schieber.eid_gr_einheit.Text);
				eigen.minwert := valr(dlg_schieber.eid_minwert.Text);
				eigen.maxwert := valr(dlg_schieber.eid_maxwert.Text);
				eigen.teilung := round(valr(dlg_schieber.eid_gd_scale_x.Text));
				startschieber := dlg_schieber.rstart.Checked;
				isok := True;
			end;
		end;
		id_schalter:
		begin
			if eigen.horizontal then dlg_schalter.rid_hor.Checked := True
			else dlg_schalter.rid_vert.Checked := True;
			dlg_schalter.eid_var.Text := eigen.varname;
			dlg_schalter.eid_gr_komm.Text := eigen.kommentar;
			dlg_schalter.eid_gr_komm2.Text := kommentar2;
			dlg_schalter.estellung0.Text := linkestellung;
			dlg_schalter.estellung1.Text := rechtestellung;
			dlg_schalter.rstart.Checked := startschieber;
			dlg_schalter.rimmer.Checked := not startschieber;
			dlg_schalter.ename.Text := Name;
			dlg_schalter.element := @self;
			if dlg_schalter.showmodal = mrOk then
			begin
				eigen.horizontal := dlg_schalter.rid_hor.Checked;
				strpcopy(eigen.varname, dlg_schalter.eid_var.Text);
				strpcopy(eigen.kommentar, dlg_schalter.eid_gr_komm.Text);
				strpcopy(kommentar2, dlg_schalter.eid_gr_komm2.Text);
				strpcopy(linkestellung, dlg_schalter.estellung0.Text);
				strpcopy(rechtestellung, dlg_schalter.estellung1.Text);
				startschieber := dlg_schalter.rstart.Checked;
				Name := dlg_schalter.ename.Text;
				isok := True;
			end;
		end;
		id_taster:
		begin
			if eigen.horizontal then dlg_taster.rid_hor.Checked := True
			else dlg_taster.rid_vert.Checked := True;
			if eigen.Grund_0 then dlg_taster.rid_to_0.Checked := True
			else dlg_taster.rid_to_1.Checked := True;
			dlg_taster.eid_var.Text := eigen.varname;
			dlg_taster.eid_gr_komm.Text := eigen.kommentar;
			dlg_taster.eid_gr_komm2.Text := kommentar2;
			dlg_taster.estellung0.Text := linkestellung;
			dlg_taster.estellung1.Text := rechtestellung;
			dlg_taster.rstart.Checked := startschieber;
			dlg_taster.rimmer.Checked := not startschieber;
			dlg_taster.ename.Text := Name;
			dlg_taster.element := @self;
			if dlg_taster.showmodal = mrOk then
			begin
				eigen.horizontal := dlg_taster.rid_hor.Checked;
				eigen.grund_0 := dlg_taster.rid_to_0.Checked;
				if eigen.grund_0 then
				begin
					if eigen.horizontal then S_Schieber.position := 0;
					if not eigen.horizontal then S_Schieber.position := 1;
				end
				else
				begin
					if eigen.horizontal then S_Schieber.position := 1;
					if not eigen.horizontal then S_Schieber.position := 0;
				end;
				strpcopy(eigen.varname, dlg_taster.eid_var.Text);
				strpcopy(eigen.kommentar, dlg_taster.eid_gr_komm.Text);
				strpcopy(kommentar2, dlg_taster.eid_gr_komm2.Text);
				strpcopy(linkestellung, dlg_taster.estellung0.Text);
				strpcopy(rechtestellung, dlg_taster.estellung1.Text);
				startschieber := dlg_taster.rstart.Checked;
				Name := dlg_taster.ename.Text;
				isok := True;
			end;
		end;
	end;

	if isok then
	begin
		s_schieber.Visible := True;
		eigenschaften := True;
		if StrLen(Eigen.Kommentar) > 0 then StrCopy(bez, Eigen.Kommentar)
		else StrCopy(bez, Eigen.VarName);

		s_Schieber.min := 0;
		s_schieber.max := eigen.teilung;

		if Alte_Richtg <> Eigen.horizontal then
		begin
			with Rect do
			begin
				Left := Startpos.X;
				Top := Startpos.Y;
				Right := Endpos.X;
				Bottom := Endpos.Y
			end;
			invalidaterect(FParent.Handle, @Rect, True);
			t := sw;
			sw := sh;
			sh := t;
			w := sw + LDist + RDist;
			if eigen.horizontal then h := sh + 2 * schrifthoehe + 12
			else h := sh + schrifthoehe + 9;
			Startpos.X := sx - LDist + 30 - 60 * Ord(Eigen.horizontal);

			if Startpos.Y + h + 30 > FParent.top + FParent.Height then h := FParent.top + FParent.Height - Startpos.Y - 30;

			if Startpos.X + w - 15 > FParent.left + FParent.Width then w := FParent.left + FParent.Width - Startpos.X + 15;
			Endpos.X := Startpos.X + w;
			Endpos.Y := Startpos.Y + h;
			t := S_Schieber.position;
			Position := Eigen.Teilung - t;
		end;
		s_Schieber.Init(FParent, @self, 4111, sx, sy, sw, sh, eigen.horizontal, eigen.Schiebertyp);
	end;
	ignore_defwnd := False;{&CK-}
end;


procedure TSchieber.Zeichne_Animation(DC: HDC);
begin
	zeichnen(dc);
end;

procedure TSchieber.Zeichne_Text(DC: HDC);
var
	bez, bez2: array[0..50] of Char;
	Wert_S: array[0..20] of Char;
	Varpos: TPoint;
	Ausr: Word;
	Wert: Real48;
	j, i: Integer;
begin
	if not sichtbar then exit;
	
	Nur_Wert := False;
  Position := S_Schieber.position;
  if not Eigen.Horizontal then Position := Eigen.Teilung - Position;
  case eigen.Schiebertyp of
    id_Schieber: if Eigen.Linear then Wert := Eigen.Minwert + (Eigen.Maxwert - Eigen.Minwert) * Position / Eigen.Teilung
      else Wert := Eigen.Minwert * Exp(Ln(Eigen.Maxwert / Eigen.Minwert) * Position / Eigen.Teilung);
    id_Schalter, id_Taster: Wert := Position;
  end;

  if StrLen(Eigen.Kommentar) > 0 then StrCopy(bez, Eigen.Kommentar)
  else StrCopy(bez, Eigen.VarName);
  if eigen.schiebertyp = id_schieber then StrPCopy(Wert_S, ': ' + realStr(Wert) + ' ')
  else
  begin
    if position = 0 then StrpCopy(Wert_S, ': ' + strpas(linkestellung))
    else StrpCopy(Wert_S, ': ' + strpas(rechtestellung));
  end;
  if strlen(kommentar2) = 0 then
  begin
    StrCat(bez, Wert_S);
    StrCat(bez, Eigen.Einheit);
    Varpos.Y := sy + sh + 1;
    Varpos.X := sx + sw div 2 + 3;
    Ausr := ta_center or ta_top;
    if Textbreite > LDist + rdist + sw then
    begin
      Varpos.X := Startpos.x + 3;
			Ausr := ta_left or ta_top;
    end;
    zeichne_text_pt(DC, Varpos, bez, f_schwarz, Schrifthoehe, Ausr, True);
  end
  else
  begin
    strcopy(bez2, kommentar2);
    StrCat(bez2, Wert_S);
    StrCat(bez2, Eigen.Einheit);
    Varpos.Y := sy + sh + 1;
    Varpos.X := sx + sw div 2 + 3;
    Ausr := ta_center or ta_top;
    if Textbreite > LDist + rdist + sw then
    begin
      Varpos.X := Startpos.x + 3;
      Ausr := ta_left or ta_top;
    end;
    zeichne_text_pt(DC, Varpos, bez, f_schwarz, Schrifthoehe, Ausr, True);
    varpos.y := varpos.y + schrifthoehe;
    zeichne_text_pt(DC, Varpos, bez2, f_schwarz, Schrifthoehe, Ausr, True);
  end;
end;


procedure TSchieber.Zeichnen(DC: HDC);

var
  bez, bez2: array[0..50] of Char;
	Wert_S: array[0..20] of Char;
  Rect: TRect;
  Varpos: TPoint;
  Min_S, Max_S: String[20];
  x, y, w, h: Integer;
  Tbreite, textbreite2, tbreite2, minhoehe: Integer;
  RDistMin: Integer;
  NeuFont, AltFont: HFont;
  Ausr: Word;
  Wert: Real48;
  textgroesse: tsize;
begin
	s_schieber.Visible := sichtbar;
	if not sichtbar then exit;
  {Schieberbreite aus neuer Fensterbreite bestimmen}

  eigen.kommentar[20] := #0;
  kommentar2[20] := #0;
  eigen.varname[20] := #0;

  x := Startpos.x;
  y := Startpos.y;
  w := Endpos.x - x;
  h := Endpos.y - y;

	if strlen(kommentar2) = 0 then minhoehe := 0
	else minhoehe := 20;
	if (h < 46 + minhoehe) and Eigen.horizontal then
	begin
		h := 46 + minhoehe;
		Endpos.y := y + h
	end;

	sx := x + LDist;
	sw := w - LDist - RDist;

	if Eigen.horizontal then
	begin
		if sw < 70 then
		begin
			sw := 70;
			w := sw + LDist + RDist;
		end
	end
	else
	begin
		if sw < 10 then
		begin
			sw := 10;
			w := sw + LDist + RDist;
		end
	end;

	{Schrifthîhe bestimmen}

	if eigen.horizontal then Schrifthoehe := (h - minhoehe) * 2 div 9 + 3
	else Schrifthoehe := sw * 2 div 5 + 9;
	if strlen(kommentar2) = 0 then bezhoehe := schrifthoehe
	else bezhoehe := 2 * schrifthoehe;
	if (h - bezhoehe < 70 + minhoehe) and not Eigen.horizontal then
	begin
		h := 70 + minhoehe + bezhoehe;
		Endpos.y := y + h
	end;

	{Schieberhîhe aus Schrifthîhe berechnen}
	if eigen.horizontal then
	begin
		sy := y + schrifthoehe + 6 + minhoehe div 10;
		sh := h - schrifthoehe - bezhoehe - 12;
	end
	else
	begin
		sy := y + 6;
		sh := h - bezhoehe - 9;
	end;

	{Schiebergrenzen zur Anzeige vorbereiten. Wird zur Textbreitenberechnung gebraucht.}
	if eigen.schiebertyp = id_schieber then
	begin
		Min_S := realStr(Eigen.Minwert);
		Max_S := realStr(Eigen.Maxwert);
	end
	else
	begin
		Min_S := strpas(linkestellung);
		Max_S := strpas(rechtestellung);
	end;
	if Eigen.Schiebertyp = id_Taster then if Eigen.Grund_0 then Min_S := '*' + strpas(linkestellung) + '*'
		else Max_S := '*' + strpas(rechtestellung) + '*';

	{Textbreite bestimmen}
	NeuFont := GetNewFont(Schrifthoehe, True);
	AltFont := selectobject(DC, NeuFont);
	if StrLen(Eigen.Kommentar) > 0 then StrCopy(bez, Eigen.Kommentar)
	else StrCopy(bez, Eigen.VarName);
	StrPCopy(Wert_S, ': ' + '-0.2222' + ' ');

	strcopy(bez2, kommentar2);

	if strlen(kommentar2) = 0 then
	begin
		StrCat(bez, Wert_S);
		StrCat(bez, Eigen.Einheit);
		textbreite2 := 0;
	end
	else
	begin
		StrCat(bez2, Wert_S);
		StrCat(bez2, Eigen.Einheit);
		GetTextExtentpoint32(DC, bez2, StrLen(bez2), textgroesse);
		Textbreite2 := textgroesse.cx;
	end;

	//	StrCat (bez,Wert_S);
	//	StrCat (bez,Eigen.Einheit);
	GetTextExtentpoint32(DC, bez, StrLen(bez), textgroesse);
	Textbreite := textgroesse.cx;

	textbreite := maximum(textbreite, textbreite2);

	if Eigen.Horizontal
		then RDistMin := 5
	else
	begin
		if length(Min_S) > length(Max_S) then StrPCopy(bez, Min_S)
		else StrPCopy(bez, Max_S);
		GetTextExtentpoint32(DC, bez, StrLen(bez), textgroesse);
		RDistMin := textgroesse.cx * 5 div 4;
	end;

	selectobject(DC, AltFont);
	deleteobject(NeuFont);

	{Fensterbreite an Textbreite anpassen. Schieberbreite bleibt unverÑndert}
	if w < Textbreite then
	begin
		w := Textbreite;
		LDist := (w - sw) div 2;
		RDist := w - sw - LDist;
		x := sx - LDist;
	end
	else if LDist + RDist > 15 then
	begin
		RDist := (Textbreite - sw) div 2;
		if RDist < RDistMin then RDist := RDistMin;
		LDist := Textbreite - sw - RDist;
		if LDist < 5 then LDist := 5;
		x := sx - LDist;
		w := sw + LDist + RDist
	end;

	if (Startpos.x > x) or (Endpos.x < x + w) or (Startpos.y > y) or (Endpos.y < y + h) then
	begin
		Rect.Left := x - 3;
		Rect.Top := y - 3;
		Rect.Right := x + w + 3;
		Rect.Bottom := y + h + 3;
		{			Invalidaterect(FParent.Handle, @Rect, True);}
	end;
	Startpos.x := x;
	Startpos.y := y;
	Endpos.x := x + w;
	Endpos.y := y + h;
	Startp_alt.x := x;
	Startp_alt.y := y;
	Endp_alt.x := x + w;
	Endp_alt.y := y + h;

	s_schieber.setbounds(sx, sy, sw, sh);

	{Schiebergrenzen anzeigen:}
	if Eigen.Horizontal then
	begin
		StrPCopy(bez, Min_S + ' ' + Max_S);
		GetTextExtentpoint32(DC, bez, StrLen(bez), textgroesse);
		Tbreite := textgroesse.cx;
		if (Tbreite >= sw + 15) and (Eigen.Schiebertyp = id_Schieber) then
		begin
			Varpos.X := sx + sw div 2;
			Varpos.Y := sy - 1;
			zeichne_text_pt(DC, Varpos, bez, f_schwarz, Schrifthoehe, ta_center or ta_bottom, False);
		end
		else
		begin
			StrPCopy(bez, Min_S);
			Varpos.X := sx + 10;
			Varpos.Y := sy - 1;
			zeichne_text_pt(DC, Varpos, bez, f_schwarz, Schrifthoehe, ta_left or ta_bottom, False);
			StrPCopy(bez, Max_S);
			Varpos.X := sx + sw - 8;
			zeichne_text_pt(DC, Varpos, bez, f_schwarz, Schrifthoehe, ta_right or ta_bottom, False);
		end;
	end
	else
	begin
		Varpos.X := sx + sw + 5;
		Varpos.Y := sy + 8 + Schrifthoehe div 2;
		if sh < 60 then Varpos.Y := sy + sh div 2;
		StrPCopy(bez, Max_S);
    zeichne_text_pt(DC, Varpos, bez, f_schwarz, Schrifthoehe, ta_left or ta_bottom, False);
    Varpos.Y := sy + sh - 12 - Schrifthoehe div 2;
    if sh < 60 then Varpos.Y := sy + sh div 2;
    StrPCopy(bez, Min_S);
    zeichne_text_pt(DC, Varpos, bez, f_schwarz, Schrifthoehe, ta_left or ta_top, False);
  end;
  {Schiebername u. Wert anzeigen}
  Position := S_Schieber.position;

  if not Eigen.Horizontal then Position := Eigen.Teilung - Position;

  case eigen.Schiebertyp of
    id_Schieber: if Eigen.Linear then Wert := Eigen.Minwert + (Eigen.Maxwert - Eigen.Minwert) * Position / Eigen.Teilung
      else Wert := Eigen.Minwert * Exp(Ln(Eigen.Maxwert / Eigen.Minwert) * Position / Eigen.Teilung);
    id_Schalter, id_Taster: Wert := Position;
  end;

  if StrLen(Eigen.Kommentar) > 0 then StrCopy(bez, Eigen.Kommentar)
  else StrCopy(bez, Eigen.VarName);
  if eigen.schiebertyp = id_schieber then StrPCopy(Wert_S, ': ' + realStr(Wert) + ' ')
  else
  begin
    if position = 0 then StrpCopy(Wert_S, ': ' + strpas(linkestellung))
    else StrpCopy(Wert_S, ': ' + strpas(rechtestellung));
	end;

  if strlen(kommentar2) = 0 then
  begin
    StrCat(bez, Wert_S);
    StrCat(bez, Eigen.Einheit);
    Varpos.Y := sy + sh + 1;
    Varpos.X := sx + sw div 2 + 3;
    Ausr := ta_center or ta_top;
    if Textbreite > LDist + rdist + sw then 
    begin 
      Varpos.X := x + 3;
      Ausr := ta_left or ta_top;
    end;
    zeichne_text_pt(DC, Varpos, bez, f_schwarz, Schrifthoehe, Ausr, True);
  end
  else
  begin
    strcopy(bez2, kommentar2);
    StrCat(bez2, Wert_S);
    StrCat(bez2, Eigen.Einheit);
    Varpos.Y := sy + sh + 1;
    Varpos.X := sx + sw div 2 + 3;
    Ausr := ta_center or ta_top;
    if Textbreite > LDist + rdist + sw then 
    begin 
      Varpos.X := x + 3;
      Ausr := ta_left or ta_top;
		end;
    zeichne_text_pt(DC, Varpos, bez, f_schwarz, Schrifthoehe, Ausr, True);
    varpos.y := varpos.y + schrifthoehe;
    zeichne_text_pt(DC, Varpos, bez2, f_schwarz, Schrifthoehe, Ausr, True);
  end;

  if markiert then zeichne_marken(DC);
  if s_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_s);
  if e_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_e);
end;


procedure TSchieber.Loeschen(DC: HDC);
var 
  Varpos: TRect;
begin
  Varpos.left := Startpos.X;
  Varpos.right := Endpos.X;
  Varpos.top := Startpos.Y;
  Varpos.bottom := Endpos.Y;
  InvalidateRect(Fparent.handle, @Varpos, True);
{ if loaddata( aus_var.name,dum_i,dum_s,minwert,maxwert) THEN
	ELSE                                                       }
  if markiert then loesche_marken(DC);
end;

procedure TSchieber.zeichnen_v(DC: HDC);
begin{zeichnen_v}
	TBasisausgabe.zeichnen_v(DC);
end;{zeichnen_v}


procedure TSchieber.AusgabeInit;
begin{AusgabeInit}
  TElement.AusgabeInit;
(*
{ aus_var.nummer := varnum(aus_var.name);}
	DeleteObject (Stift);         {&CK4: vor Neu-Erzeugung alten Stift lîschen}
	Stift := createFontIndirect(FontRec);
*)
end;{AusgabeInit}

function TSchieber.In_marke(Punkt: TPoint; var marke: PPoint; var op: TOperation;
  var Versatz: PPoint): Boolean;
begin{In_Marke}
  In_Marke := TBasisAusgabe.In_marke(Punkt, marke, op, Versatz);
end;{In_Marke}

{%PK neu}
procedure TSchieber.Element_Kopieren(var P: PElement);
var 
  Elem: PSchieber;
begin
  Elem := new(PSchieber, Init(startpos, endpos, l_farbe, f_farbe, True, eigen.Schiebertyp, fparent, False));
  inherited Element_Kopieren(PElement(Elem));
  Elem^.eigen := eigen;
	Elem^.sx := sx;
  Elem^.sy := sy;
  Elem^.sw := sw;
  Elem^.sh := sh;
  elem^.ldist := ldist;
  elem^.RDist := rdist;
  elem^.Stift := Stift;
  Elem^.FontRec := FontRec;
  Elem^.Textbreite := Textbreite;
  elem^.schrifthoehe := schrifthoehe;

  if s_schieber = NIL then
  begin
    elem^.s_Schieber_min := s_schieber_min;
    elem^.s_schieber_max := s_schieber_max;
    elem^.s_schieber_position := s_schieber_position;
  end
  else
  begin
    elem^.s_Schieber_min := s_schieber.min;
    elem^.s_Schieber_max := s_schieber.max;
    elem^.s_schieber_position := s_schieber.position;
    //		elem^.s_Schieber.Init(FParent, elem, 4111, elem^.sx,elem^.sy,elem^.sw,elem^.sh, elem^.eigen.horizontal,eigen.Schiebertyp);
    //		elem^.s_schieber.visible:=true;
  end;

  elem.kommentar2 := kommentar2;
  elem.linkeStellung := linkeStellung;
	elem.rechteStellung := rechteStellung;
  elem.startschieber := startschieber;
  P := Elem;
end;

{**********************}
{*   Benutzer_Bitmap  *}
{**********************}

constructor Tbenutzer_bitmap.INIT(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);
  {&SB19: neu}
begin
  Telement.INIT(Position1, Position2, lfarb, ffarb, markiert_, nparent);
  endpos.x := startpos.x + 1;
  endpos.y := startpos.y + 1;
  typ := ed_benutzer_bitmap;
  horizontal_gespiegelt := False;
  vertikal_gespiegelt := False;
  inc(bitmap_zaehler);
  bitmap_nr := bitmap_zaehler;
  bild_datei := '';
  bild := tbitmap.Create;
  bild_dc := 0;
end;

destructor Tbenutzer_bitmap.DONE;{&SB19: neu}
var 
  datei: file;
begin
  bild.Free;

	datei_loeschen(td + '\bmp' + stri(bitmap_nr) + '.tmp');{&SB117: ge‰ndert}

  telement.done;
end;

procedure Tbenutzer_bitmap.maske_erstellen;{&SB19: neu}
var
	scr: hdc;
	px, py: Word;
	pcolor: TcoloR;
begin
	scr := getdc(fparent.handle);
	if fileexists(td + '\bmp' + stri(bitmap_nr) + '.tmp') then
	begin
		entkomprimiere(td + '\bmp' + stri(bitmap_nr) + '.tmp', td + '\bild____.bmp');
		bild.loadfromfile(td + '\bild____.bmp');
		bild.PixelFormat := pf32bit; 
		datei_loeschen(td + '\bild____.bmp');
		bild_breite := bild.Width;
		bild_hoehe := bild.Height;
		{    if tgedit(fparent).bild_pal=0 then tgedit(fparent).bild_pal:=bild.palette;}
		bild_dc := bild.canvas.handle;
	end;
	releasedc(fparent.handle, scr);
end;

procedure Tbenutzer_bitmap.spiegeln(horizontal, vertikal: Boolean);
var
	px, py: Word;
	pcolor, pcolor2: TcoloR;
	scr: hdc;
  hicolor: Boolean;
begin
  if bild_dc <> 0 then
  begin
    scr := getdc(fparent.handle);
    if getdevicecaps(scr, numcolors) <= 256 then hicolor := False 
    else hicolor := True;
    releasedc(fparent.handle, scr);
    if horizontal_gespiegelt <> horizontal then
    begin
      for px := 0 to (bild_breite - 1) div 2 do for py := 0 to bild_hoehe - 1 do
        begin
          pcolor := bild.canvas.pixels[px, py];
          pcolor2 := bild.canvas.pixels[bild_breite - px - 1,py];
          if not hicolor then
          begin
            pcolor := palettergb(getrvalue(pcolor), getgvalue(pcolor), getbvalue(pcolor));
            pcolor2 := palettergb(getrvalue(pcolor2), getgvalue(pcolor2), getbvalue(pcolor2));
          end;
          bild.canvas.pixels[bild_breite - px - 1,py] := pcolor;
					bild.canvas.pixels[px, py] := pcolor2;
				end;
		end;
		if vertikal_gespiegelt <> vertikal then
    begin
      for px := 0 to bild_breite - 1 do for py := 0 to (bild_hoehe - 1) div 2 do
				begin
          pcolor := bild.canvas.pixels[px, py];
          pcolor2 := bild.canvas.pixels[px, bild_hoehe - py - 1];
          if not hicolor then
          begin
            pcolor := palettergb(getrvalue(pcolor), getgvalue(pcolor), getbvalue(pcolor));
            pcolor2 := palettergb(getrvalue(pcolor2), getgvalue(pcolor2), getbvalue(pcolor2));
          end;
          bild.canvas.pixels[px, bild_hoehe - py - 1] := pcolor;
          bild.canvas.pixels[px, py] := pcolor2;
				end;
    end;
  end;
end;

function Tbenutzer_Bitmap.In_marke(Punkt: TPoint; var marke: PPoint; var op: TOperation; var Versatz: PPoint): Boolean;
  {&SB19: neu}
var 
  quadrat: Trect;
begin{in_marke}
  in_marke := False;
  if markiert then
  begin{Pr¸fung}
    markenrechteck(startpos.x, startpos.y, quadrat);{ Rechteck um den Startpunkt erzeugen }
		if innerhalb_p(@Punkt, @quadrat) then
    begin{startpunkt}
      startp_alt := startpos;
      marke := @startpos;
			In_marke := True;
      op := all;
      s_markiert := True;
      e_markiert := False;
    end;{startpunkt}
  end{Pr¸fung}
end;{in_marke}


procedure Tbenutzer_bitmap.Zeichnen(DC: HDC);{&SB19: neu}
var
  zwischenbild: tbitmap;
	tempcanvas: tcanvas;
begin{zeichnen}
	if not sichtbar then exit;

	if bild_dc <> 0 then
	begin
		TransparentBitBltEx(Bild.Canvas.Handle, dc, Rect(0, 0, Bild_Breite, Bild_Hoehe), Rect(startpos.x, startpos.y, startpos.x + Bild_Breite, startpos.y + Bild_Hoehe), clWhite);
(*		if pakmaform.global_zwischenspeichern then
		begin
			if dc = tgedit(fparent).hintergrund_canvas.handle then tempcanvas := tgedit(fparent).hintergrund_canvas
			else tempcanvas := tgedit(fparent).animations_canvas;
			tempcanvas.copymode := srcand;
			tempcanvas.draw(startpos.x, startpos.y, maske);
			tempcanvas.copymode := srcinvert;
			tempcanvas.draw(startpos.x, startpos.y, bild);
			tempcanvas.copymode := srccopy;
		end
		else
		begin
			tempcanvas := fparent.canvas;
			zwischenbild := tbitmap.Create;
			zwischenbild.Width := bild_breite;
			zwischenbild.Height := bild_hoehe;
			zwischenbild.canvas.copyrect(rect(0,0,bild_breite, bild_hoehe), tempcanvas, rect(startpos.x, startpos.y, startpos.x + bild_breite, startpos.y + bild_hoehe));
			zwischenbild.canvas.copymode := srcand;
			zwischenbild.canvas.draw(0,0,maske);
			zwischenbild.canvas.copymode := srcinvert;
			zwischenbild.canvas.draw(0,0,bild);
			zwischenbild.canvas.copymode := srccopy;
			tempcanvas.draw(startpos.x, startpos.y, zwischenbild);
			zwischenbild.Free;
		end;*)
	end;
	endpos.x := startpos.x + bild_breite;
	endpos.y := startpos.y + bild_hoehe;
  if markiert then zeichne_marken(DC);
  if s_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_s);
  if e_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_e);
end;{Zeichnen}

procedure Tbenutzer_bitmap.Loeschen(DC: HDC);{&SB19: neu}
begin{Loeschen}
	if not sichtbar then exit;

  if bild_dc <> 0 then
  begin
		if not pakmaform.global_zwischenspeichern then
    begin
      fparent.canvas.copymode := whiteness;
      fparent.canvas.draw(startpos.x, startpos.y, Bild);
      fparent.canvas.copymode := srccopy;
    end;
  end;
  if markiert then loesche_marken(DC);
end;{Loeschen}

procedure Tbenutzer_bitmap.Element_Kopieren(var P: PElement);{&SB19: neu}
var 
  Elem: Pbenutzer_bitmap;
begin
  Elem := new(Pbenutzer_bitmap, Init(startpos, endpos, l_farbe, f_farbe, True, fparent));
  inherited Element_Kopieren(PElement(Elem));
  Elem^.bild_datei := bild_datei;
	elem^.horizontal_gespiegelt := horizontal_gespiegelt;
  elem^.vertikal_gespiegelt := vertikal_gespiegelt;
  elem^.alt_horizontal := alt_horizontal;
  elem^.alt_vertikal := alt_vertikal;
	datei_kopieren(td + '\bmp' + stri(bitmap_nr) + '.tmp', td + '\bmp' + stri(bitmap_zaehler) + '.tmp');
	elem^.maske_erstellen;
  elem^.spiegeln(False, False);
  P := Elem;
end;

{ ***************** }
{ **  Tdreieck   ** }
{ ***************** }

constructor Tdreieck.INIT(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);{&SB99: neu}
begin
  Telement.INIT(Position1, Position2, lfarb, ffarb, markiert_, nparent);
	typ := ed_dreieck;
  winkel_links := True;
end;

procedure Tdreieck.Zeichnen(DC: HDC);{&SB99: neu}
var 
  stift, alterstift: hpen;
  pinsel, alterpinsel: hbrush;
  lopin: TLogbrush;
  recht: Trect;
  ecken: array[0..2] of tpoint;
begin{Zeichnen}
  if not sichtbar then exit;

  rechteck(startpos.x, startpos.y, endpos.x, endpos.y, recht);

  if f_farbe = f_keine then lopin.lbstyle := bs_null 
	else lopin.lbstyle := bs_solid;{&SB102: ge‰ndert}
  lopin.lbcolor := f_farbe;
  pinsel := createbrushindirect(lopin);
  if liniendicke = 0 then stift := createpen(ps_null, 1,l_farbe)
  else stift := createpen(linienmuster, liniendicke, l_farbe);

  alterstift := selectobject(DC, stift);
  alterpinsel := selectobject(DC, Pinsel);

  if winkel_links then
  begin
    ecken[0].x := startpos.x;
    ecken[0].y := startpos.y;
    ecken[1].x := endpos.x;
    ecken[1].y := endpos.y;
    ecken[2].x := startpos.x;
    ecken[2].y := endpos.y;
	end
  else
  begin
    ecken[0].x := startpos.x;
    ecken[0].y := startpos.y;
    ecken[1].x := endpos.x;
    ecken[1].y := startpos.y;
    ecken[2].x := endpos.x;
    ecken[2].y := endpos.y;
  end;
  polygon(dc, ecken, 3);

  selectobject(DC, alterpinsel);
  selectobject(DC, alterstift);
  deleteobject(Stift);
  deleteobject(pinsel);
  if markiert then Zeichne_marken(DC);
	if s_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_s);
  if e_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_e);
end;{Zeichnen}

procedure Tdreieck.Loeschen(DC: HDC);{&SB99: neu}
var 
  stift, alterstift: hpen;
  pinsel, alterpinsel: hbrush;
  lopin: TLogbrush;
  recht: Trect;
  ecken: array[0..2] of tpoint;
begin{Loeschen}
  if not sichtbar then exit;

  rechteck(startpos.x, startpos.y, endpos.x, endpos.y, recht);

  if f_farbe = f_keine then lopin.lbstyle := bs_null 
	else lopin.lbstyle := bs_solid;{&SB102: ge‰ndert}
  lopin.lbcolor := f_weiss;
  pinsel := createbrushindirect(lopin);
  if (linienmuster <> ps_null) and (liniendicke <> 0) then stift := createpen(ps_solid, liniendicke, f_weiss)
  else stift := createpen(ps_null, liniendicke, f_weiss);

  alterstift := selectobject(DC, stift);
  alterpinsel := selectobject(DC, Pinsel);

  if winkel_links then
  begin
    ecken[0].x := startpos.x;
    ecken[0].y := startpos.y;
    ecken[1].x := endpos.x;
    ecken[1].y := endpos.y;
    ecken[2].x := startpos.x;
    ecken[2].y := endpos.y;
	end
  else
  begin
    ecken[0].x := startpos.x;
    ecken[0].y := startpos.y;
    ecken[1].x := endpos.x;
    ecken[1].y := startpos.y;
    ecken[2].x := endpos.x;
    ecken[2].y := endpos.y;
  end;
  polygon(dc, ecken, 3);

  selectobject(DC, alterpinsel);
  selectobject(DC, alterstift);
  deleteobject(Stift);
  deleteobject(pinsel);
  if markiert then loesche_marken(DC);
end;{loeschen}

{%PK neu}
procedure Tdreieck.Element_Kopieren(var P: PElement);{&SB99: neu}
var 
  Elem: Pdreieck;
begin
  Elem := new(Pdreieck, Init(startpos, endpos, l_farbe, f_farbe, True, fparent));
  inherited Element_Kopieren(PElement(Elem));
  P := Elem;

  elem^.winkel_links := winkel_links;{&SB113: neu}
end;

(*PROCEDURE Tdreieck.Zeichne_marken(DC :HDC); {&SB99: neu}
var x,y : integer;
begin {Zeichne_marken}
	x := startpos.x;
	y := startpos.y;
	IF s_markiert AND e_markiert THEN   { Kˆnnte durch Einladen passieren, }
	BEGIN                               { darf aber auf keinen Fall passieren }
	 s_markiert := false;               { f¸hrt zu Systemabsturz }
   e_markiert := false;
  END;
  z_marke(DC,s_s^.st.typ,s_markiert,x,y);
  {Endmarke wird nicht gezeichnet:}
{  x := endpos.x;
  y := endpos.y;
  z_marke(DC,e_s^.st.typ,e_markiert,x,y);}

end;  {Zeichne_marken}*)


(*FUNCTION  Tdreieck.In_marke(Punkt : TPoint; var marke : PPoint; var op : TOperation; var Versatz : PPoint): boolean;
	 {&SB99: neu}
var quadrat : Trect;
begin {in_marke}
	 in_marke := false;
   if markiert then
	 begin {Pr¸fung}
     markenrechteck(startpos.x,startpos.y,quadrat); { Rechteck um den Startpunkt erzeugen }
     if innerhalb_p(@Punkt,@quadrat) then
       begin {startpunkt}
       startp_alt := startpos;
			 marke := @startpos;
			 In_marke := true;
			 op := all;
       s_markiert := true;
			 e_markiert := false;
      end;   {startpunkt}
	 end  {Pr¸fung}
end;  {in_marke}*)

function Tdreieck.Punkt_innerhalb(DC: HDC; Punkt: Tpoint): Byte;{&SB99: neu}
var 
	recht: Trect;
  innerhalb: Boolean;
begin
  innerhalb := False;
  punkt_innerhalb := 255;
  rechteck(startpos.x, startpos.y, endpos.x, endpos.y, recht);

  if innerhalb_p(@punkt, @recht) then {&SB116: ge‰ndert}
    if (punkt.x = startpos.x) or (punkt.x = endpos.x) or (punkt.y = startpos.y) or (punkt.y = endpos.y) then
    begin
      if ((punkt.x = startpos.x) or (((punkt.y = endpos.y) and (startpos.y <= endpos.y)) or ((punkt.y = startpos.y) and
				(startpos.y > endpos.y))) and (winkel_links and (startpos.x <= endpos.x))) or ((punkt.x = startpos.x) or (((punkt.y = endpos.y) and (startpos.y > endpos.y)) or ((punkt.y = startpos.y) and
        (startpos.y <= endpos.y))) and (not winkel_links and (startpos.x > endpos.x))) or ((punkt.x = endpos.x) or (((punkt.y = startpos.y) and (startpos.y <= endpos.y)) or ((punkt.y = endpos.y) and
				(startpos.y > endpos.y))) and (winkel_links and (startpos.x > endpos.x))) or ((punkt.x = endpos.x) or (((punkt.y = startpos.y) and (startpos.y <= endpos.y)) or ((punkt.y = endpos.y) and
        (startpos.y > endpos.y))) and (not winkel_links and (startpos.x <= endpos.x))) then innerhalb := True;
    end
		else
    begin
      if (winkel_links and (startpos.x <= endpos.x)) then
      begin
        if ((startpos.y <= endpos.y) and ((punkt.x - recht.left) / (punkt.y - recht.top) <= (recht.right - recht.left) / (recht.bottom - recht.top))) or
					((startpos.y > endpos.y) and ((recht.bottom - punkt.y) / (punkt.x - recht.left) >= (recht.bottom - recht.top) /
          (recht.right - recht.left))) then innerhalb := True;
      end
      else if (not winkel_links and (startpos.x > endpos.x)) then
      begin
        if ((startpos.y > endpos.y) and ((punkt.x - recht.left) / (punkt.y - recht.top) <= (recht.right - recht.left) / (recht.bottom - recht.top))) or
					((startpos.y <= endpos.y) and ((recht.bottom - punkt.y) / (punkt.x - recht.left) >= (recht.bottom - recht.top) /
          (recht.right - recht.left))) then innerhalb := True;
      end
			else if (winkel_links and (startpos.x > endpos.x)) then
      begin
				if ((startpos.y >= endpos.y) and ((punkt.x - recht.left) / (punkt.y - recht.top) >= (recht.right - recht.left) / (recht.bottom - recht.top))) or
          ((startpos.y < endpos.y) and ((recht.bottom - punkt.y) / (punkt.x - recht.left) <= (recht.bottom - recht.top) /
          (recht.right - recht.left))) then innerhalb := True;
      end
      else if (not winkel_links and (startpos.x <= endpos.x)) then
      begin
        if ((startpos.y <= endpos.y) and ((punkt.x - recht.left) / (punkt.y - recht.top) >= (recht.right - recht.left) / (recht.bottom - recht.top))) or
          ((startpos.y > endpos.y) and ((recht.bottom - punkt.y) / (punkt.x - recht.left) <= (recht.bottom - recht.top) /
          (recht.right - recht.left))) then innerhalb := True;
      end;
    end;

  if innerhalb then
  begin
    startp_alt := startpos;
		endp_alt := endpos;
		punkt_innerhalb := 0;
		if not (Markiert) then zeichne_marken(DC);
    markiert := True;
  end;
end;

(*rechteck(startpos.x,startpos.y,endpos.x,endpos.y,recht);
if innerhalb_p(@punkt,@recht) then
  begin
	 startp_alt := startpos;
	 endp_alt := endpos;
	 punkt_innerhalb := 0;
	 if not (Markiert) THEN zeichne_marken(DC);
	 markiert := true;
	end;*)


{ Tvideo }

constructor Tvideo.INIT(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR;
	markiert_: Boolean; nparent: TForm);
begin
	inherited;
	Typ := ed_Video;
	VideoOriginalgroesse := True;
	cVideo := TDCAVIPlayer.Create(FParent);
	cVideo.Visible := False;
	cVideo.Parent := FParent;
	cVideo.Transparent := False;
	cVideo.Center := False;
	in_hintergrund_zeichnen := False;
end;

destructor TVideo.DONE;
begin
	cVideo.Stop;
	cVideo.Free;
	inherited;
end;

function TVideo.ErstelleVideo: Boolean;
begin
	cVideo.AutoSize := VideoOriginalgroesse;
	cVideo.Stretch := not VideoOriginalgroesse;
	if not VideoOriginalgroesse then
	begin
		cVideo.Width := Video_Breite;
		cVideo.Height := Video_Hoehe;
	end;
	cVideo.FileName := VideoDatei;
	ErstelleVideo := cVideo.FrameCount > 0;
end;

procedure Tvideo.Element_Kopieren(var P: PElement);
var Elem: PVideo;
begin
	Elem := new(PVideo, Init(startpos, endpos, l_farbe, f_farbe, True, fparent));
	inherited Element_Kopieren(PElement(Elem));
	P := Elem;
	PVideo(P).VideoDatei := VideoDatei;
	PVideo(P).Video_Breite := Video_Breite;
	PVideo(P).Video_Hoehe := Video_Hoehe;
	PVideo(P).VideoOriginalgroesse := VideoOriginalgroesse;
	PVideo(P).StartFrame := StartFrame;
	PVideo(P).VideoIntervall := VideoIntervall;
	PVideo(P).ErstelleVideo;
	PVideo(P).cVideo.Seek(StartFrame);
end;

procedure Tvideo.Zeichnen(DC: HDC);
	var
		stift, alterstift: hpen;
		pinsel, alterpinsel: hbrush;
		lopin: TLogbrush;
		recht: Trect;
begin
	inherited;
	if cVideo.FrameCount > 0 then
	begin
		endpos.x := startpos.x + cVideo.Width;
		endpos.y := startpos.y + cVideo.Height;
		if not sichtbar then exit;		
	end
	else
	begin
		endpos.x := startpos.x + Video_Breite;
		endpos.y := startpos.y + Video_Hoehe;
		if not sichtbar then exit;
		rechteck(startpos.x, startpos.y, endpos.x, endpos.y, recht);
		lopin.lbcolor := clRed;
		lopin.lbstyle := bs_hatched;
		lopin.lbHatch := hs_fdiagonal;
		pinsel := createbrushindirect(lopin);
		stift := createpen(ps_solid, 1, clRed);

		alterstift := selectobject(DC, stift);
		alterpinsel := selectobject(DC, Pinsel);

		rectangle(DC, recht.left, recht.top, recht.right, recht.bottom);

		selectobject(DC, alterpinsel);
		selectobject(DC, alterstift);
		deleteobject(Stift);
		deleteobject(pinsel);
	end;
	if markiert then Zeichne_marken(DC);
	if s_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_s);
	if e_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_e);
end;

procedure TVideo.Loeschen(DC: HDC);
var
	stift, alterstift: hpen;
	pinsel, alterpinsel: hbrush;
	lopin: TLogbrush;
	recht: Trect;
begin{Loeschen}
	if not sichtbar then exit;
	if cVideo.FrameCount = 0 then
	begin
		rechteck(startpos.x, startpos.y, endpos.x, endpos.y, recht);
		lopin.lbcolor := clWhite;
		lopin.lbstyle := bs_hatched;
		lopin.lbHatch := hs_fdiagonal;
		pinsel := createbrushindirect(lopin);
		stift := createpen(ps_solid, 1, clWhite);

		alterstift := selectobject(DC, stift);
		alterpinsel := selectobject(DC, Pinsel);

		rectangle(DC, recht.left, recht.top, recht.right, recht.bottom);

		selectobject(DC, alterpinsel);
		selectobject(DC, alterstift);
		deleteobject(Stift);
		deleteobject(pinsel);
	end;
	if markiert then loesche_marken(DC);
end;

end.
