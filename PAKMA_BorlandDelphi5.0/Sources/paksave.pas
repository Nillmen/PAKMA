{************************************************
 *             P A K M A  für Windows           *
 *                                              *
 *               Unit PAKSAVE                   *
 ************************************************

 Diese Unit stellt die Speicher-, Lade- und Kopierroutinen für Pakma 2.5 zur Verfügung

{&SB7: komplette Unit neu erstellt}
{&SB29: belegten Arbeitsspeicher wieder freigeben}
{&SB37: Editieren nach dem Laden gesperrt}
{&SB38: gelegentlicher Menüfehler beim Laden von Projekten}
{&SB39*: Verbesserungen von Fehlern von Pakma 2.5.12; * steht für a-...}
{&SB43: Reihenfolge der Fenster beim Laden beibehalten}
{&SB47: Reihenfolge der Fenster beim Laden beibehalten: schnellere Routinen; kein Konvertieren notwendig}
{&SB50*: Verbesserungen von Fehlern von Pakma 2.5.18; * steht für a-...}
{&SB52*: Verbesserungen von Fehlern von Pakma 2.5.19; * steht für a-...}
{&SB63*: Verbesserungen von Fehlern von Pakma 2.5.26; * steht für a-...}
{&SB72: Reihenvektoren wieder eingeführt}
{&SB90: Skalierung nun auch nach dem Schließen des Startwerte-Dialogs korrekt}
{&SB91: Lade-Verzeichnis bleibt erhalten}
{&SB99: Dreieck als neues Element}
{&SB102: Liniendicke, Linienmuster, Füllmuster}
{&SB103: Projektladen nun auch möglich, wenn Kernprogramm im Projekt leer ist}
{&SB107: Ältere Projekte werden nun ohne Info-Dialog sofort geladen; Messagebeep bei älteren und neueren Projekten}
{&SB111: Liniendicke bei 2.5-Projekten standardmäßig auf 2}
{&SB117: Dateien löschen nun auch unter NT möglich}
{&SB119: Liniendicke bei 2.5-Projekten nun richtig eingestellt}

unit paksave;

{$r-}

interface

uses fpakrang, winprocs, wintypes, elemente, msutils, pakbalk, pakzeig, pakgraf, relem, fpakout, dialogs, controls, sysutils, messages, graphics, pakmain, fwasladen, pakglob, classes, fpakeig;

const 
	max_record_size = 65000;{maximale Größe eines Komponenten-Records; darf auf keinen Fall geändert werden!}
	longint_size = 4;{darf auf keinen Fall geändert werden!}
	projekt_header_size = 38;{darf auf keinen Fall geändert werden!}

type
	ppuffer = ^puffer;
	puffer = array[1..max_record_size] of Byte;

	pprojekt_header = ^rprojekt_header;
  rprojekt_header = record{dieser Record darf auf keinen Fall verändert werden!}
		pakmaname: String[25];
    version: Real48;
		dateigroesse: Longint;
    unterdaten_anzahl: Word;
  end;

{Neue Recordvariablen immer ganz unten anfügen und die alten nicht löschen oder verändern -
dadurch wird gewährleistet, daß sowohl ältere als auch neuere Pakma-Versionen jede Datei-Version
lesen können: Ältere Pakma-Versionen ignorieren dann einfach die neuen Recordvariablen einer neueren
Datei-Version, wohingegen neuere Pakma-Versionen je nach Datei-Version den neuen Recordvariablen
Standardwerte zuweisen müssen, da diese ja nicht geladen werden können.


Beispiel: Gelesen werden soll der Record "rbeispiel"

			Definition in Pakma 2.5:              	Definition in Pakma 2.6:
			rbeispiel=record												rbeispiel=record
				s1,s2:string[20];                       s1,s2:string[20];
				i1,i2:integer;                          i1,i2:integer;
				b1,b2:boolean;                          b1,b2:boolean;
			end;                                      w1,w2:word; (*neue Variablen von Pakma 2.6*)
																								s3:string[20]; (*neue Variable von Pakma 2.6; nicht oben bei s1,s2 anfügen!*)
																							end;


	 Wird der neue Pakma 2.6-Record nun in Pakma 2.5 geladen, so ignoriert Pakma 2.5 schlichtweg die
	 Variablen w1, w2 und s3 - sie haben in Pakma 2.5 ja sowieso keine Verwendung. Da die Darstellung
	 aufgrund diverser Neuerungen von Pakma 2.6 jetzt aber evtl. nicht unbedingt der gewünschten Form
	 entspricht, wird der Benutzer beim Öffnen einer Datei mit höherer Versionsnummer auf diesen Umstand
   hingewiesen. Unbekannte Elemente werden als rote Rechteckte in den Dimensionen des neuartigen Ele-
	 ments gezeichnet.
	 Wird hingegen der alte Pakma 2.5-Record in Pakma 2.6 geladen, so fehlen die Variablen w1, w2 und s3.
	 Diese müssen daher durch eine Versionsabfrage auf Standardwerte gesetzt werden, z.B.:

			if projekt_header.version=2.5 then
			begin
				w1:=10;
				w2:=0;
				s3:='Beispiel';
			end;

	 Diese Abfrage sollte nicht allgemein wie "if projekt_header.version<pakma_version" geschehen,
	 sondern auf jede ältere Version eigens eingehen, da nicht ganz so alte Versionen ja evtl.
	 schon einige der Neuerungen beinhalten und sie mit einer generellen Abfrage mit Standardwerten
	 überschrieben werden würden. Auch bei der Kombination "neue Pakma-Version - alte Datei-Version"
   erscheint daher ein Informationsdialog beim Laden der Datei.

	 Allgemein gilt, daß beliebig viele neue Elemente erstellt werden können. Deren abzuspeicherende
	 Variablen (ohne Unterelemente) dürfen zusammen nur nicht größer als max_record_size sein; außerdem
   können keine Pointer (sondern nur deren Inhalt) und auch keine generellen Strings wie "s1:string;",
   sondern immer nur Strings konstanter Länge wie "s1:string[100];" gespeichert werden.

	 Folgende Dinge müssen beim Erstellen eines neuen Elements deklariert werden:
			- gemäß dem Namen bei TEd_Werkzeug eine Konstante in pakconst.pas erstellen, z.B.:
					 id_ed_neuelement=18;
			- einen neuen Record-Typ (und einen Pointer darauf) in dieser Unit erstellen, der alle
				abzuspeichernden Variablen umfaßt (z.B. so wie rreines_element_daten für TElement)
			- die entsprechenden Speicher- und Laderoutinen bei speichere_daten_element bzw.
				lade_daten_element hinzufügen, die neue Konstante id_ed_neuelement in die case-
				Anweisung in der jeweiligen Routine aufnehmen und bei speichere_daten_element in
				die Funktion get_element_typ eintragen
			- bei Elementen, die keine Unterelemente besitzen (also fast alle) unbedingt darauf
				achten, beim Speichern der Variable unterelemente_anzahl den Wert 0 zuzuweisen
			- durch die Angabe einer anderen Zahl als 0 bei unterelemente_anzahl wird schlichtweg noch
				mal so oft ein Record-Block geladen; dadurch kann im Prinzip auch die maximale Record-
				größe von max_record_size umgangen werden, indem einfach "Unterelemente" definiert werden,
				die immer einen Teil der benötigten Variablen abspeichern; Unterelemente müssen ferner
				nicht die selbe Größe besitzen - in ihrem Header wird die jeweilige Größe ja immer an-
				gegeben; außerdem ist das Unterelemente-Format kompatibel zu datei_anhaengen bzw. datei_
				abtrennen, so daß z.B. auch Bilder als "Unterelemente" angehangen werden können; selbst
				bei unbekannten Elementen (einer späteren Version) werden diese geladen, nur nicht ver-
				wendet - dadurch wird sichergestellt, daß die Position in der Datei auf das nächste
				Element gesetzt wird}


	pprojekt_daten = ^rprojekt_daten;
	rprojekt_daten = record
		x, y: Smallint;
		breite, hoehe: Word;
		zoomed: Boolean;
		ausgabefenster_anzahl: Byte;
		zwischenspeichern: Boolean;

		kern_compiliert: Byte;
		reproschieber: Smallint;
		serielle_werte: array[1..4] of Longint;
		build: Smallint;
		visedit: Boolean;
		was_zuerst_laden: twas_zuerst_laden;
		ablauf: Byte;
		editor_rect, startf_rect, rangef_rect: ttrect;
		graphendatenimmerzeichnen: Boolean;
		serielle_werte_vorb: array[1..4] of array[2..8] of Longint;
		editor_befehle, editor_normale_befehle, editor_mess_befehle, editor_variablen: Boolean;
		import_werte_spaltenanzahl: Longint;

		gitteranzeigen: Boolean;
		gitterfarbe: tcolor;
		gitterposition: tgitterposition;
		gitterursprungx, gitterursprungy, gitterweite: Integer;
		editorX_rect: ttrect;
		graphendatenimmeraktualisieren: boolean;
		bemerkungen_seek: longint;
		editorX_ActivePage: Integer;
		SerielleMaus_Werte_Vorb: array[1..4] of array[1..8] of Longint;
		GenaueExceptions: Boolean;
		Cassy_Werte_Vorb_u_meter: array[1..8] of array[1..8] of Longint;
		Cassy_Werte_Vorb_zaehlen: array[1..8] of array[1..8] of Longint;
		AutoCassySOK: Boolean;
		{hier neue Variablen einfügen}
	end;

	pimport_werte_vorb = ^rimport_werte_vorb;
	rimport_werte_vorb = array[1..8] of Longint;

	PAusgabefenster_Erweiterungen = ^RAusgabefenster_Erweiterungen;
	RAusgabefenster_Erweiterungen = record
		Build: smallint;
		{hier neue Variablen einfügen}
	end;

	pausgabefenster_daten = ^rausgabefenster_daten;
	rausgabefenster_daten = record
		unterdaten_anzahl: Word;
		titel: String[255];
		x, y: Smallint;
		breite, hoehe: Word;
		fenster_status: Longint;
		linienfarbe, fuellfarbe: TcoloR;

    stempel_ein: Boolean;
		stempelschritt: Smallint;
    element_anzahl: Word;
    bild_datei: String[250];
		bild_datum: Longint;
    bild_id, bild_status, bild_typ: Byte;
		bild_x, bild_y: Smallint;

		bezug_graphx, bezug_graphy, bezug_index: Integer;
    bezug_punkt: tverb_punkt;

    EbenenGruppenAnzahl, GewaehlteEbenenGruppe: Integer;
		EbenenAnzahl, AktiveEbene: integer;
		{hier neue Variablen einfügen}
	end;

	PSerielle_Daten = ^RSerielle_Daten;
	RSerielle_Daten = record
		Build: Smallint;
		Unterdaten_Anzahl: Word;
		Serielle_Werte: array[1..4] of array[1..8] of Longint;
	end;

	PSerielleMaus_Daten = ^RSerielleMaus_Daten;
	RSerielleMaus_Daten = record
		Build: Smallint;
		Unterdaten_Anzahl: Word;
		SerielleMaus_Werte: array[1..4] of array[1..8] of Longint;
	end;

	PCassy_Daten = ^RCassy_Daten;
	RCassy_Daten = record
		Build: Smallint;
		Unterdaten_Anzahl: Word;
		Cassy_Werte_u_meter: array[1..8] of array[1..8] of Longint;
		Cassy_Werte_zaehlen: array[1..8] of array[1..8] of Longint;
	end;

	pelement_typ_daten = ^relement_typ_daten;
	relement_typ_daten = record
		typ: Byte;
		unterelemente_anzahl: Word;
	end;

	PElement_Erweiterungen = ^RElement_Erweiterungen;
	RElement_Erweiterungen = record
		Ebene: integer;
		s_PhiNull, e_PhiNull: Smallint;
		startpos_long,
		endpos_long: TPoint;
		{hier neue Variablen einfügen}
	end;

	preines_element_daten = ^rreines_element_daten;
	rreines_element_daten = record
		Typ: Byte;
		unterelemente_anzahl: Word;
		startpos,
		endpos: tpoints;
		s_s,
		e_s: tpos_struct;
		stempeln,
		polar: Boolean;
		l_farbe,
		f_farbe: TcoloR;
		l_breite: Smallint;
		radius: Smallint;

		liniendicke, linienmuster: Byte;{&SB102: neu}

		Name: String[255];
		in_hintergrund_zeichnen: Boolean;
		{hier neue Variablen einfügen}
	end;

	pvektor_daten = ^rvektor_daten;
	rvektor_daten = record
		Typ: Byte;
		unterelemente_anzahl: Word;
		startpos,
		endpos: tpoints;
		s_s,
		e_s: tpos_struct;
		stempeln,
		polar: Boolean;
		l_farbe,
		f_farbe: TcoloR;
		l_breite: Smallint;
		radius: Smallint;

		darstellung: Byte;

		liniendicke, linienmuster: Byte;{&SB102: neu}

		Name: String[255];

		neu_e_s: tpos_struct;
		in_hintergrund_zeichnen: Boolean;
		{hier neue Variablen einfügen}
	end;

	pfeder_daten = ^rfeder_daten;
	rfeder_daten = record
		Typ: Byte;
		unterelemente_anzahl: Word;
		startpos,
		endpos: tpoints;
		s_s,
		e_s: tpos_struct;
		stempeln,
		polar: Boolean;
		l_farbe,
		f_farbe: TcoloR;
		l_breite: Smallint;
		radius: Smallint;

		breite,
		strichanzahl: Smallint;

		liniendicke, linienmuster: Byte;{&SB102: neu}

		Name: String[255];
		in_hintergrund_zeichnen: Boolean;
		{hier neue Variablen einfügen}
	end;

	pwiderstandkette_daten = ^rwiderstandkette_daten;
	rwiderstandkette_daten = record
		Typ: Byte;
		unterelemente_anzahl: Word;
		startpos,
		endpos: tpoints;
		s_s,
		e_s: tpos_struct;
		stempeln,
		polar: Boolean;
		l_farbe,
		f_farbe: TcoloR;
		l_breite: Smallint;
		radius: Smallint;

		W_breite,
		W_laenge,
		W_anzahl: Smallint;
		W_auto,
    l_auto,
		w_laenge_auto: Boolean;
    W_pos: tpointreal;
		f_l: Real48;

		Name: String[255];
		in_hintergrund_zeichnen: Boolean;
    w_anzahlbez: String[20];
		{hier neue Variablen einfügen}
	end;

	ptext_daten = ^rtext_daten;
	rtext_daten = record
		Typ: Byte;
		unterelemente_anzahl: Word;
		startpos,
		endpos: tpoints;
		s_s,
		e_s: tpos_struct;
		stempeln,
		polar: Boolean;
		l_farbe,
		f_farbe: TcoloR;
		l_breite: Smallint;
		radius: Smallint;

		zeile: array[0..255] of Char;
		schriftart,
		schriftgroesse: array[0..25] of Char;
		schriftgroessewert: Word;
		schrift_fett: Boolean;

		Name: String[255];
		in_hintergrund_zeichnen: Boolean;
		{hier neue Variablen einfügen}
	end;

	pskala_daten = ^rskala_daten;
	rskala_daten = record
		Typ: Byte;
		unterelemente_anzahl: Word;
		startpos,
		endpos: tpoints;
		s_s,
		e_s: tpos_struct;
		stempeln,
		polar: Boolean;
		l_farbe,
		f_farbe: TcoloR;
		l_breite: Smallint;
		radius: Smallint;
		liniendicke, linienmuster: Byte;{&SB102: neu}
		Name: String[255];
		in_hintergrund_zeichnen: Boolean;

		ReferenzName: String[255];
		ReferenzPunkt: TVerb_Punkt;
		RichtungX: Boolean;
		StrichAbstand: Real48;
		EinheitPositionObenLinks, NullZeichnen, UnterteilungMehrZeichnen: Boolean;
		{hier neue Variablen einfügen}
	end;

	pbitmap_daten = ^rbitmap_daten;
	rbitmap_daten = record
		Typ: Byte;
		unterelemente_anzahl: Word;
    startpos,
    endpos: tpoints;
    s_s,
		e_s: tpos_struct;
		stempeln,
		polar: Boolean;
		l_farbe,
		f_farbe: TcoloR;
		l_breite: Smallint;
    radius: Smallint;

    bildnr: Smallint;
    horizontal_gespiegelt,
		vertikal_gespiegelt: Boolean;

		Name: String[255];
    in_hintergrund_zeichnen: Boolean;
    {hier neue Variablen einfügen}
	end;

	ppfeil_daten = ^rpfeil_daten;
  rpfeil_daten = record
		Typ: Byte;
    unterelemente_anzahl: Word;
		startpos,
		endpos: tpoints;
		s_s,
		e_s: tpos_struct;
		stempeln,
		polar: Boolean;
    l_farbe,
		f_farbe: TcoloR;
    l_breite: Smallint;
		radius: Smallint;

		breite: TVarbezug;
    breite_f: Real48;
    Laenge: Real48;
    dreh_mitte: Boolean;
    lauf_faktor: Real48;
		alter_wert: Real48;
    Editierbreite: Smallint;

		liniendicke, linienmuster: Byte;{&SB102: neu}

    Name: String[255];
		in_hintergrund_zeichnen: Boolean;
    {hier neue Variablen einfügen}
	end;

	ppfeilNeu_daten = ^rpfeilNeu_daten;
	rpfeilNeu_daten = record
		Typ: Byte;
		unterelemente_anzahl: Word;
		startpos,
		endpos: tpoints;
		s_s,
		e_s: tpos_struct;
		stempeln,
		polar: Boolean;
		l_farbe,
		f_farbe: TcoloR;
		l_breite: Smallint;
		radius: Smallint;

		breite: TVarbezug;
		breite_f: Real48;
		Laenge: Real48;
		FesteLaenge: Boolean;
		dreh_mitte: Boolean;
		lauf_faktor: Real48;
		Editierbreite: Smallint;
		liniendicke, linienmuster: Byte;
		Name: String[255];
		in_hintergrund_zeichnen: Boolean;
		alter_wert: Real48;
		{hier neue Variablen einfügen}
	end;

	pvektor_reihe_daten = ^rvektor_reihe_daten;{&SB72: geändert}
	rvektor_reihe_daten = record
		Typ: Byte;
		unterelemente_anzahl: Word;
		startpos,
		endpos: tpoints;
    s_s,
    e_s: tpos_struct;
		stempeln,
    polar: Boolean;
    l_farbe,
		f_farbe: TcoloR;
		l_breite: Smallint;
		radius: Smallint;

		Element_anzahl: Byte;
		Element_Anzahlbez: String[20];
		reihe_endpos: tpoints;
		es_s: tpos_struct;
		vektorkette,
		winkel_summe: Boolean;

		L_SS_breite,
		L_FF_breite,
		res_Vek_breite: Smallint;
		L_SS_farbe,
		L_FF_farbe,
		res_vek_farbe: TcoloR;
		L_SS,
		L_FF,
		res_vek,
		Fuss,
		Spitze: Boolean;

		Name: String[255];
		bild_datei: shortstring;
		horizontal_gespiegelt, vertikal_gespiegelt: Boolean;
		xoffset, yoffset: Smallint;
		in_hintergrund_zeichnen: Boolean;
		linienmuster: Byte;
		reihe_endpos_long: TPoint;
		{hier neue Variablen einfügen}
	end;

	pvektor_reihe_sub_daten = ^rvektor_reihe_sub_daten;{&SB72: geändert}
	rvektor_reihe_sub_daten = record
		typ: TVerb_typ;
		Elt_Nr: Byte;
		s_sR,
		e_sR: tpos_struct_reihe_save;

    {hier neue Variablen einfügen}
	end;

	pgrossanzeige_daten = ^rgrossanzeige_daten;
	rgrossanzeige_daten = record
    Typ: Byte;
    unterelemente_anzahl: Word;
    startpos,
    endpos: tpoints;
		s_s,
		e_s: tpos_struct;
		stempeln,
		polar: Boolean;
    l_farbe,
		f_farbe: TcoloR;
		l_breite: Smallint;
    radius: Smallint;

    aus_var: TVarBezug;
		eigen: TGrossEigenRec;
    ZahlPos: tpoints;
		Stift: Word;
    verhaeltnis: Real48;

    Name: String[255];
		{hier neue Variablen einfügen}
	end;

  pschieber_daten = ^rschieber_daten;
	rschieber_daten = record
		Typ: Byte;
		unterelemente_anzahl: Word;
    startpos,
		endpos: tpoints;
    s_s,
    e_s: tpos_struct;
		stempeln,
    polar: Boolean;
		l_farbe,
		f_farbe: TcoloR;
    l_breite: Smallint;
    radius: Smallint;

    sx, sy, sw, sh: Smallint;
    eigen: TSchieberEigenRec;
    Stift: Word;
    Position: Smallint;
		Textbreite: Smallint;
		LDist, RDist: Smallint;
    schrifthoehe: Smallint;

		Name: String[255];
		kommentar2: array[0..20] of Char;
		linkeStellung, rechteStellung: array[0..50] of Char;
		startschieber: Boolean;
    {hier neue Variablen einfügen}
  end;

	pgraph_daten = ^rgraph_daten;
  rgraph_daten = record
    Typ: Byte;
		unterelemente_anzahl: Word;
    startpos,
    endpos: tpoints;
		s_s,
    e_s: tpos_struct;
		stempeln,
		polar: Boolean;
    l_farbe,
		f_farbe: TcoloR;
    l_breite: Smallint;
    radius: Smallint;

    eigen: TGraphEigenRec;
		maxvar, anzgraf: Word;
		standard, standard_typ, standard_color: Boolean;
    startpunkt_x, startpunkt_y,
    endpunkt_x, endpunkt_y: array[1..3] of Real48;
    startpunkt_ok, endpunkt_ok: array[1..3] of Boolean;
		darstellung: array[1..5] of Boolean;

		Name: String[255];
		{hier neue Variablen einfügen}
  end;

	pgraph_sub_daten = ^rgraph_sub_daten;
	rgraph_sub_daten = record
		graf_data: grafen;
    graf_ident: Smallint;
    {hier neue Variablen einfügen}
  end;

  pzeigerinstrument_daten = ^rzeigerinstrument_daten;
	rzeigerinstrument_daten = record
		Typ: Byte;
		unterelemente_anzahl: Word;
		startpos,
    endpos: tpoints;
    s_s,
		e_s: tpos_struct;
    stempeln,
    polar: Boolean;
		l_farbe,
		f_farbe: TcoloR;
    l_breite: Smallint;
		radius: Smallint;

		aus_var: TVarBezug;
    eigen: TZeigerEigenRec;
		xc, yc: Smallint;
		sinus_l, cosinus_l: winkelfeld;

    Name: String[255];
		{hier neue Variablen einfügen}
  end;

  pbalken_daten = ^rbalken_daten;
	rbalken_daten = record
		Typ: Byte;
    unterelemente_anzahl: Word;
		startpos,
    endpos: tpoints;
		s_s,
		e_s: tpos_struct;
		stempeln,
    polar: Boolean;
    l_farbe,
    f_farbe: TcoloR;
    l_breite: Smallint;
		radius: Smallint;

		aus_var: TVarBezug;
    eigen: TBalkenEigenRec;
    graf_data: BDaten;
    xc, yc: Smallint;

    Name: String[255];
		BezeichnerObenRechts: Boolean;
		{hier neue Variablen einfügen}
	end;

	pbenutzer_bitmap_daten = ^rbenutzer_bitmap_daten;
  rbenutzer_bitmap_daten = record
		Typ: Byte;
    unterelemente_anzahl: Word;
    startpos,
		endpos: tpoints;
		s_s,
    e_s: tpos_struct;
    stempeln,
		polar: Boolean;
		l_farbe,
    f_farbe: TcoloR;
    l_breite: Smallint;
    radius: Smallint;

		bild_datei: shortstring;
    horizontal_gespiegelt,
    vertikal_gespiegelt: Boolean;

		Name: String[255];
    in_hintergrund_zeichnen: Boolean;
		{hier neue Variablen einfügen}
	end;

	pdreieck_daten = ^rdreieck_daten;{&SB102: neu}
	rdreieck_daten = record
		Typ: Byte;
		unterelemente_anzahl: Word;
		startpos,
		endpos: tpoints;
		s_s,
		e_s: tpos_struct;
		stempeln,
		polar: Boolean;
		l_farbe,
		f_farbe: TcoloR;
		l_breite: Smallint;
		radius: Smallint;

		winkel_links: Boolean;

		liniendicke, linienmuster: Byte;{&SB102: neu}

		Name: String[255];
		in_hintergrund_zeichnen: Boolean;
		{hier neue Variablen einfügen}
	end;

	pvideo_daten = ^rvideo_daten;
	rvideo_daten = record
		Typ: Byte;
		unterelemente_anzahl: Word;
		startpos,
		endpos: tpoints;
		s_s,
		e_s: tpos_struct;
		stempeln,
		polar: Boolean;
		l_farbe,
		f_farbe: TcoloR;
		l_breite: Smallint;
		radius: Smallint;

		VideoDatei: String[255];
		Video_Breite, Video_Hoehe: Integer;
		VideoOriginalgroesse: Boolean;

		Name: String[255];
		in_hintergrund_zeichnen: Boolean;
		VideoCounter, StartFrame: Longint;
		{hier neue Variablen einfügen}
	end;

var
	pakma_version: Real48;
	pakma_build: Smallint;
	recsize: Word;
	projekt_daten: rprojekt_daten;

	projekt_header: rprojekt_header;{&SB102: hierher verschoben}

	speichere_puffer, lade_puffer: ppuffer;
	lade_verzeichnis: String;

function entkomprimiere(quelle, ziel: String): Longint;
function komprimiere(quelle, ziel: String): Longint;
procedure erstelle_datei(ndatei: shortstring);
function dateigroesse(dateiname: shortstring): Longint;
procedure datei_anhaengen(var datei: file; quelle: shortstring);
procedure datei_abtrennen(var datei: file; ziel: shortstring);
function datei_kopieren(quelle, ziel: shortstring): Byte;
function datei_speicherbar(dateiname: shortstring; ueberschreiben: Boolean): Byte;
procedure speichere_block(var datei: file; block: pointer; blockgroesse: Longint);
function lade_block(var datei: file): pointer;
function get_projektdateiversion(dateiname: shortstring): Real48;
procedure check_version(version: Real48);
function projekt_neuer_als(version: Real48; build: Smallint): Boolean;
function check_dateigroesse(dateiname: shortstring; groesse: Longint): Boolean;
function check_dateityp(dateityp, ident_string: String): Boolean;
function getdrivefromfile(ndatei: shortstring): Char;
function getdirfromfile(ndatei: shortstring): String;{&SB91: neu}
function getnamefromfile(ndatei: shortstring): String;
function getnamewithoutextfromfile(ndatei: shortstring): String;
function getextfromfile(ndatei: shortstring): String;
function FindFileInSubDirs(var FileName: String): Boolean;

function speichere_projekt(dateiname: shortstring; ueberschreiben: Boolean): Byte;
function lade_projekt(dateiname: shortstring; zeige_was_zuerst_laden_dialog: Boolean): Byte;
function speichere_ausgabefenster(dateiname: shortstring; fenster: tgedit; ueberschreiben: Boolean): Byte;
function lade_ausgabefenster(dateiname: shortstring; var fenster: tgedit): Byte;
function speichere_editor(dateiname: shortstring; ueberschreiben: Boolean): Byte;
function lade_editor(dateiname: shortstring): Byte;
function speichere_range(dateiname: shortstring; ueberschreiben: Boolean): Byte;
function lade_range(dateiname: shortstring): Byte;
function speichere_messdaten(dateiname: shortstring; ueberschreiben: Boolean): Byte;
function lade_messdaten(dateiname: shortstring): Byte;
function speichere_serielle_messdaten(dateiname: shortstring; ueberschreiben: Boolean): Byte;
function lade_serielle_messdaten(dateiname: shortstring): Byte;
procedure speichere_daten_editor(var datei: file);
procedure lade_daten_editor(var datei: file);
procedure speichere_daten_range(var datei: file);
procedure lade_daten_range(var datei: file);
procedure speichere_daten_graph(var datei: file);
procedure lade_daten_graph(var datei: file; anhaengen: Boolean);
procedure speichere_daten_messdaten(var datei: file);
procedure lade_daten_messdaten(var datei: file);
procedure speichere_daten_serielle_messdaten(var datei: file);
procedure lade_daten_serielle_messdaten(var datei: file);
procedure speichere_daten_serielle_mausmessdaten(var datei: file);
procedure lade_daten_serielle_mausmessdaten(var datei: file);
procedure speichere_daten_ausgabefenster(var datei: file; fenster: tgedit);
function lade_daten_ausgabefenster(var datei: file): tgedit;
procedure speichere_daten_element(var datei: file; teil: pointer);
function lade_daten_element(var datei: file; fenster: tgedit): pointer;

implementation

uses pakconst, forms, fdebug, lzrw1, paklzrw, foeffnen, febenen, fpakedit, pakmessx;

function entkomprimiere(quelle, ziel: String): Longint;
begin
  if lzrwentkomprimiere(quelle, ziel) <> 0 then
  begin
		pakmaform.lzrw.compressmode := good;
		pakmaform.lzrw.inputfile := quelle;
    pakmaform.lzrw.outputfile := ziel;
    entkomprimiere := pakmaform.lzrw.decompress;
  end;
end;

function komprimiere(quelle, ziel: String): Longint;
begin
	pakmaform.lzrw.compressmode := good;
	pakmaform.lzrw.inputfile := quelle;
  pakmaform.lzrw.outputfile := ziel;
	komprimiere := pakmaform.lzrw.compress;
end;

procedure erstelle_datei(ndatei: shortstring);
var
	varfile: file;
begin
	if not fileexists(ndatei) then
	begin
		assignfile(varfile, ndatei);
		rewrite(varfile);
		closefile(varfile);
	end;
end;

function dateigroesse(dateiname: shortstring): Longint;
var
	datei: file;
begin
  assignfile(datei, dateiname);
  reset(datei, 1);
	dateigroesse := filesize(datei);
  closefile(datei);
end;

procedure datei_anhaengen(var datei: file; quelle: shortstring);
var
	quelldatei: file;
	pz, quelldatei_groesse, temp_pos: Longint;
	byterec: array[1..1000] of Byte;
begin
	temp_pos := filepos(datei);
	reset(datei, longint_size);
	seek(datei, roundup(temp_pos * recsize, longint_size));
	recsize := longint_size;
	if not fileexists(quelle) then quelldatei_groesse := 0
	else quelldatei_groesse := dateigroesse(quelle);
	blockwrite(datei, quelldatei_groesse, 1);
	if quelldatei_groesse <> 0 then
	begin
		reset(datei, 1);
		recsize := 1;
		seek(datei, filesize(datei));
		assignfile(quelldatei, quelle);
		reset(quelldatei, 1);
		for pz := 1 to quelldatei_groesse div 1000 do
		begin
			blockread(quelldatei, byterec[1], 1000);
			blockwrite(datei, byterec[1], 1000);
		end;
		blockread(quelldatei, byterec[1], quelldatei_groesse mod 1000);
		blockwrite(datei, byterec[1], quelldatei_groesse mod 1000);
		closefile(quelldatei);
	end;
end;

procedure datei_abtrennen(var datei: file; ziel: shortstring);
var
	zieldatei: file;
	pz, temp_pos, zieldatei_groesse: Longint;
	byterec: array[1..1000] of Byte;
begin
  temp_pos := filepos(datei);
	reset(datei, longint_size);
  seek(datei, roundup(temp_pos * recsize, longint_size));
	recsize := longint_size;
  blockread(datei, zieldatei_groesse, 1);
  if zieldatei_groesse <> 0 then
  begin
    temp_pos := filepos(datei);
    reset(datei, 1);
    recsize := 1;
    seek(datei, temp_pos * longint_size);
    assignfile(zieldatei, ziel);
    rewrite(zieldatei, 1);
    for pz := 1 to zieldatei_groesse div 1000 do
    begin
			blockread(datei, byterec[1], 1000);
      blockwrite(zieldatei, byterec[1], 1000);
		end;
    blockread(datei, byterec[1], zieldatei_groesse mod 1000);
		blockwrite(zieldatei, byterec[1], zieldatei_groesse mod 1000);
    closefile(zieldatei);
  end;
end;

function datei_kopieren(quelle, ziel: shortstring): Byte;
var 
	buf, buf2: array[0..255] of Char;
begin
  if not fileexists(quelle) then datei_kopieren := id_datei_nicht_gefunden
	else
{if fileexists(ziel) and not ueberschreiben then datei_kopieren:=id_datei_existiert_bereits
else}
  begin
(*	quelldatei_groesse:=dateigroesse(quelle);
	assignfile(quelldatei,quelle);
	reset(quelldatei,1);
	assignfile(zieldatei,ziel);
	rewrite(zieldatei,1);
	for pz:=1 to quelldatei_groesse div 1000 do
	begin
		blockread(quelldatei,byterec[1],1000);
		blockwrite(zieldatei,byterec[1],1000);
	end;
	blockread(quelldatei,byterec[1],quelldatei_groesse mod 1000);
	blockwrite(zieldatei,byterec[1],quelldatei_groesse mod 1000);
	closefile(quelldatei);
	closefile(zieldatei);*)
		strpcopy(buf, quelle);
    strpcopy(buf2, ziel);
    if copyfile(buf, buf2, False) then datei_kopieren := id_ok 
    else datei_kopieren := id_cancel;
	end;
end;

function datei_speicherbar(dateiname: shortstring; ueberschreiben: Boolean): Byte;
var 
  speichern: Longint;
	ergebnis: Word;
  datei: file;
begin
	speichern := id_ok;
  if not ueberschreiben and fileexists(dateiname) then
  begin
    ergebnis := Messagedlg({$ifdef fra}'File already exists. Overwrite?'
      {$else}{$ifdef usa}'File already exists. Overwrite?'
			{$else}'Datei existiert bereits. Überschreiben?'{$endif}{$endif}, mtConfirmation, [mbYes, mbNo], 0);
		if ergebnis = mrNo then speichern := id_datei_existiert_bereits;
	end;
  if speichern = id_ok then
  begin
    assignfile(datei, dateiname);
		{$i-}
    rewrite(datei);
    {$i+}
    if ioresult <> 0 then
		begin
      Messagedlg({$ifdef fra}'Protection de sauvegarder est active'
        {$else}{$ifdef usa}'Drive or file is write-protected'
				{$else}'Datei ist schreibgeschützt'{$endif}{$endif}, mtError, [mbOK], 0);
			speichern := id_datei_ist_schreibgeschuetzt;
		end
		else closefile(datei);
	end;
	datei_speicherbar := speichern;
end;

procedure speichere_block(var datei: file; block: pointer; blockgroesse: Longint);
var
  temp_pos: Longint;
begin
  temp_pos := filepos(datei);
  reset(datei, longint_size);
  seek(datei, roundup(temp_pos * recsize, longint_size));
  recsize := longint_size;
  blockwrite(datei, blockgroesse, 1);
  temp_pos := filepos(datei);
  speichere_puffer := block;
  reset(datei, 1);
  seek(datei, temp_pos * recsize);
	recsize := 1;
  blockwrite(datei, speichere_puffer^[1], blockgroesse);
end;

function lade_block(var datei: file): pointer;
var 
  pz, blockgroesse, temp_pos: Longint;
begin
	temp_pos := filepos(datei);
	reset(datei, longint_size);
  seek(datei, roundup(temp_pos * recsize, longint_size));
	recsize := longint_size;
  blockread(datei, blockgroesse, 1);
  temp_pos := filepos(datei);
	if blockgroesse <> 0 then
  begin
		if blockgroesse <= max_record_size then
    begin
      reset(datei, 1);
      seek(datei, temp_pos * recsize);
      recsize := 1;
			blockread(datei, lade_puffer^[1], blockgroesse);
      lade_block := lade_puffer;
    end
    else
		begin
      reset(datei, 1);
			seek(datei, temp_pos * recsize + blockgroesse);
			recsize := 1;
      lade_block := NIL;
		end;
  end
	else lade_block := NIL;
end;

function get_projektdateiversion(dateiname: shortstring): Real48;
var
	datei: file;
  tempdatei: String;
	buf, laufwerk: array[0..255] of Char;
begin
  strpcopy(laufwerk, dateiname[1] + ':\');
	if (betriebssystem.dwPlatformId = ver_platform_win32_nt) or netz or (getdrivetype(laufwerk) <> drive_fixed) then
  begin
		tempdatei := td + '\' + getnamewithoutextfromfile(dateiname) + '.tmp';
    datei_kopieren(dateiname, tempdatei);
    strpcopy(buf, tempdatei);
    setfileattributes(buf, faarchive);
	end
  else tempdatei := dateiname;
  if fileexists(tempdatei) then
	begin
		assignfile(datei, tempdatei);
    {$i-}
    reset(datei, 1);
    {$i+}
		if ioresult <> 0 then get_projektdateiversion := 0
    else
    begin
      closefile(datei);
			reset(datei, projekt_header_size);
      blockread(datei, projekt_header, 1);
      closefile(datei);
			if copy(projekt_header.pakmaname, 1,5) <> 'Pakma' then get_projektdateiversion := 2.4
			else get_projektdateiversion := projekt_header.version;
		end;
    if (betriebssystem.dwPlatformId = ver_platform_win32_nt) or netz or (getdrivetype(laufwerk) <> drive_fixed) then datei_loeschen(tempdatei);
	end
	else get_projektdateiversion := 0;
end;

procedure check_version(version: Real48);
var
  messagetextstring: shortstring;
  messagetext: array[0..255] of Char;
begin
  if version > pakma_version then
  begin
    messagebeep(0);{&SB107: neu}

		messagetextstring := {$ifdef fra}'This file was created with a newer version of Pakma (' + strr(version, 2) +
      '). Therefore not all options of this new version are useable. Unknown elements are displayed' +
      ' as red rectangles.'
      {$else}{$ifdef usa}'This file was created with a newer version of Pakma (' + strr(version, 2) +
			'). Therefore not all options of this new version are useable. Unknown elements are displayed' +
      ' as red rectangles.'
      {$else}'Diese Datei wurde mit einer neueren PAKMA-Version (' + strr(version, 2) +
      ') erstellt. Daher können nicht alle Optionen dieser neuen Version' +
			' ausgenutzt werden. Unbekannte Elemente werden als rote Rechtecke dargestellt.'{$endif}{$endif};
    Messagedlg(messagetextstring, mtInformation, [mbOK], 0);
  end;
  if version < pakma_version then
	begin
		//		messagebeep(0); {&SB107: neu}

(*		messagetextstring:={$ifdef fra}'This file was created with an older version of Pakma ('+strr(version,2)+
					 '). Therefore not all options of the now used newer version are useable. You should check the new options '+
							'and save the file with your newer version.'
				{$else}{$ifdef usa}'This file was created with an older version of Pakma ('+strr(version,2)+
					 '). Therefore not all options of the now used newer version are useable. You should check the new options '+
							'and save the file with your newer version.'
					{$else}            'Diese Datei wurde mit einer älteren Pakma-Version ('+strr(version,2)+
						 ') erstellt. Daher können nicht alle Optionen der momentan verwendeten neueren Version'+
							' ausgenutzt werden. Sie sollten die neuen Optionen überprüfen und die Datei mit Ihrer neuen Version '+
										'abspeichern.'{$endif}{$endif};
		strpcopy(messagetext,messagetextstring);
		Messagedlg(application^.mainwindow^.handle,messagetext,{$ifdef fra}'Old file version'{$else}{$ifdef usa}
			 'Old file version'{$else}'Alte Datei-Version'{$endif}{$endif},mb_iconexclamation);*)
  end;
end;

function projekt_neuer_als(version: Real48; build: Smallint): Boolean;
begin
	projekt_neuer_als := True;
	if projekt_header.version < version then projekt_neuer_als := False
  else if (projekt_header.version = version) and (projekt_daten.build < build) then projekt_neuer_als := False;
end;

function check_dateigroesse(dateiname: shortstring; groesse: Longint): Boolean;
begin
	if groesse <> dateigroesse(dateiname) then
	begin
    Messagedlg({$ifdef fra}'File is corrupted'
			{$else}{$ifdef usa}'File is corrupted'
      {$else}'Datei ist beschädigt'{$endif}{$endif}, mtError, [mbOK], 0);
    check_dateigroesse := False;
	end
  else check_dateigroesse := True;
end;

function check_dateityp(dateityp, ident_string: String): Boolean;
var
  messagetextstring: String;
  messagetext: array[0..255] of Char;
begin
	if dateityp <> ident_string then
  begin
    messagetextstring := {$ifdef fra}'This is no ' + ident_string + '-file but a ' + dateityp +
			'-file.'
      {$else}{$ifdef usa}'This is no ' + ident_string + '-file but a ' + dateityp +
			'-file.'
      {$else}'Dies ist keine ' + ident_string + '-Datei sondern eine ' + dateityp +
			'-Datei.'{$endif}{$endif};
		Messagedlg(messagetextstring, mtError, [mbOK], 0);
		check_dateityp := False;
	end
	else check_dateityp := True;
end;

function getdrivefromfile(ndatei: shortstring): Char;
begin
	if pos(':', ndatei) = 0 then getdrivefromfile := 'c'
	else getdrivefromfile := ndatei[1];
end;

function getdirfromfile(ndatei: shortstring): String;{&SB91: neu}
var
	pz: Longint;
begin
	pz := length(ndatei);
	while (pz > 1) and (ndatei[pz] <> '\') do dec(pz);
	getdirfromfile := copy(ndatei, 1,pz - 1);
end;

function getnamefromfile(ndatei: shortstring): String;
var
	pz: Longint;
begin
	pz := length(ndatei);
	while (pz > 0) and (ndatei[pz] <> '\') do dec(pz);
	getnamefromfile := copy(ndatei, pz + 1,length(ndatei) - pz);
end;

function getnamewithoutextfromfile(ndatei: shortstring): String;
var
	pz: Longint;
begin
	pz := length(ndatei);
	while (pz > 0) and (ndatei[pz] <> '\') do	dec(pz);
	ndatei := copy(ndatei, pz + 1,length(ndatei) - pz);
	if pos('.', ndatei) <> 0 then
	begin
		pz := length(ndatei);
		while (pz > 1) and (ndatei[pz] <> '.') do dec(pz);
		getnamewithoutextfromfile := copy(ndatei, 1,pz - 1);
	end
	else getnamewithoutextfromfile := ndatei;
end;

function getextfromfile(ndatei: shortstring): String;
var
	pz: Longint;
begin
	pz := length(ndatei);
	while (pz > 1) and (ndatei[pz] <> '.') do dec(pz);
	getextfromfile := copy(ndatei, pz, length(ndatei) - pz + 1);
end;

function FindFileInSubDirs(var FileName: String): Boolean;
var Dirs: TSearchRec;
		Dir, Name, OldName, TempFileName: String;
begin
	FindFileInSubDirs := False;
	Dir := GetDirFromFile(FileName);
	Name := GetNameFromFile(FileName);
	FindFirst(Dir + '\*', faDirectory, Dirs);
	OldName := '';
	while (ioresult = 0) and (OldName <> Dirs.Name) do
	begin
		OldName := Dirs.Name;
		if (Dirs.Name <> '.') and (Dirs.Name <> '..') then
			if FileExists(Dir + '\' + Dirs.Name + '\' + Name) then
			begin
				FileName := Dir + '\' + Dirs.Name + '\' + Name;
				FindFileInSubDirs := True;
				findclose(Dirs);
				exit;
			end
			else
			begin
				TempFileName := Dir + '\' + Dirs.Name + '\' + Name;
				if FindFileInSubDirs(TempFilename) then
				begin
					FileName := TempFileName;
					FindFileInSubDirs := True;
					findclose(Dirs);
					exit;
				end;
			end;
		FindNext(Dirs);
	end;
	findclose(Dirs);
end;

function speichere_projekt(dateiname: shortstring; ueberschreiben: Boolean): Byte;
var
	datei: file;
	ergebnis: Word;
	fensterzaehler, speichern: Byte;
	pz, pz2: Longint;
	import_werte_vorb: rimport_werte_vorb;
	Ausgabefenster: TGEdit;
	TempBitmap: TBitmap;

	procedure speichere_daten_alle_ausgabefenster;{&SB43: geändert}
	var
		rangfolge, pz: Longint;
	begin
		for rangfolge := 0 to fensterzaehler - 1 do for pz := 0 to pakmaform.ausgaben^.Count - 1 do if tgedit(pakmaform.ausgaben^.items^[pz]).rangfolge_nr = rangfolge then
					speichere_daten_ausgabefenster(datei, tgedit(pakmaform.ausgaben^.items^[pz]));
  end;
	procedure check_alle_bilder_id;
  var 
    bild_id_zaehler: Byte;
		pz, pz2: Longint;
	begin
    for pz := 0 to pakmaform.ausgaben^.Count - 1 do tgedit(pakmaform.ausgaben^.items^[pz]).bild_gespeichert := id_bild_nicht_gespeichert;
    bild_id_zaehler := 0;
    for pz := 0 to pakmaform.ausgaben^.Count - 1 do if (tgedit(pakmaform.ausgaben^.items^[pz]).bild_status <> id_bild_keines) and
				(tgedit(pakmaform.ausgaben^.items^[pz]).bild_gespeichert = id_bild_nicht_gespeichert) then
      begin
				inc(bild_id_zaehler);
				tgedit(pakmaform.ausgaben^.items^[pz]).bild_gespeichert := id_bild_master;
        tgedit(pakmaform.ausgaben^.items^[pz]).bild_id := bild_id_zaehler;
        for pz2 := 0 to pakmaform.ausgaben^.Count - 1 do if (tgedit(pakmaform.ausgaben^.items^[pz2]).bild_status <> id_bild_keines) and
						(tgedit(pakmaform.ausgaben^.items^[pz2]).bild_gespeichert = id_bild_nicht_gespeichert) then
						if (tgedit(pakmaform.ausgaben^.items^[pz2]).bild_datei = tgedit(pakmaform.ausgaben^.items^[pz]).bild_datei) and
							(tgedit(pakmaform.ausgaben^.items^[pz2]).bild_datum = tgedit(pakmaform.ausgaben^.items^[pz]).bild_datum) then
						begin
							tgedit(pakmaform.ausgaben^.items^[pz2]).bild_gespeichert := id_bild_slave;
							tgedit(pakmaform.ausgaben^.items^[pz2]).bild_id := tgedit(pakmaform.ausgaben^.items^[pz]).bild_id;
						end;
			end;
	end;
begin
	if cEvaluation then
	begin
		MessageDlg('Das Speichern von Projekten ist mit ' + PAKMAName + ' leider nicht möglich.', mtInformation, [mbOK], 0);
		exit;
	end;
	if pakmaform.projektoptionen.kern_compiliert <> id_nicht_compiliert then pakmaform.projektoptionen.kern_compiliert := compiliert;
	with projekt_header do
	begin
		pakmaname := 'Pakma-Projekt';
		version := pakma_version;
		dateigroesse := 0;{wird später ermittelt und korrigiert}
		if pakmaform.projektoptionen.kern_compiliert <> id_nicht_compiliert then unterdaten_anzahl := 4
		else unterdaten_anzahl := 3;{Aufwärtskompatibilität}
		for pz := 1 to 4 do for pz2 := 1 to 8 do if serielle_werte[pz].daten[pz2].anzahl <> 0 then inc(unterdaten_anzahl);
		if pakmaform.projektoptionen.visedit then inc(unterdaten_anzahl);
		unterdaten_anzahl := unterdaten_anzahl + import_werte.spaltenanzahl;
		for pz := 1 to import_werte.spaltenanzahl do for pz2 := 1 to 8 do if import_werte.spalten[pz].daten[pz2].anzahl <> 0 then inc(unterdaten_anzahl);
		for pz := 1 to 4 do for pz2 := 1 to 8 do if seriellemaus_werte[pz].daten[pz2].anzahl <> 0 then inc(unterdaten_anzahl);
		for pz := 1 to 8 do for pz2 := 1 to 8 do if cassy_werte[pz].daten_u_meter[pz2].anzahl <> 0 then inc(unterdaten_anzahl);
		for pz := 1 to 8 do for pz2 := 1 to 8 do if cassy_werte[pz].daten_zaehlen[pz2].anzahl <> 0 then inc(unterdaten_anzahl);
	end;
	fensterzaehler := pakmaform.ausgaben^.Count;
	with projekt_daten do
	begin
		x := pakmaform.left;
    y := pakmaform.top;
		breite := pakmaform.Width;
		hoehe := pakmaform.Height;
		zoomed := hauptf_rect.zoomed;
    ausgabefenster_anzahl := fensterzaehler;
		zwischenspeichern := pakmaform.global_zwischenspeichern;
		kern_compiliert := pakmaform.projektoptionen.kern_compiliert;
		reproschieber := pakmaform.sgeschwindigkeit.Position;
		for pz := 1 to 4 do serielle_werte[pz] := pakmessx.serielle_werte[pz].daten[1].anzahl;
		for pz := 1 to 4 do for pz2 := 2 to 8 do serielle_werte_vorb[pz][pz2] := pakmessx.serielle_werte[pz].daten[pz2].anzahl;
		build := pakma_build;
		visedit := pakmaform.projektoptionen.visedit;
		was_zuerst_laden := pakmaform.projektoptionen.was_zuerst_laden;
		if pakmaform.boriginal.down then ablauf := id_start_original;
		if pakmaform.breproduktion.down then ablauf := id_start_repro;
		if pakmaform.bmodell.down then ablauf := id_start_modell;
		startf_rect := pakglob.startf_rect;
		rangef_rect := pakglob.rangef_rect;
		editor_rect := pakglob.editor_rect;
		graphendatenimmerzeichnen := pakmaform.mgraphendatenimmerzeichnen.Checked;
		editor_befehle := pakmaform.editor_befehle;
		editor_normale_befehle := pakmaform.editor_normale_befehle;
		editor_mess_befehle := pakmaform.editor_mess_befehle;
		editor_variablen := pakmaform.editor_variablen;
		import_werte_spaltenanzahl := import_werte.spaltenanzahl;
		gitteranzeigen := pakmaform.gitteranzeigen;
		gitterfarbe := pakmaform.gitterfarbe;
		gitterposition := pakmaform.gitterposition;
		gitterursprungx := pakmaform.gitterursprungx;
		gitterursprungy := pakmaform.gitterursprungy;
		gitterweite := pakmaform.gitterweite;
		editorX_rect := pakglob.editorX_rect;
		editorX_ActivePage := pakglob.editorX_ActivePage;
		graphendatenimmeraktualisieren := pakmaform.mGraphendatenimmeraktualisieren.Checked;
		bemerkungen_seek := -1;
		for pz := 1 to 4 do for pz2 := 1 to 8 do seriellemaus_werte_vorb[pz][pz2] := pakmessx.seriellemaus_werte[pz].daten[pz2].anzahl;
		for pz := 1 to 8 do for pz2 := 1 to 8 do cassy_werte_vorb_u_meter[pz][pz2] := pakmessx.cassy_werte[pz].daten_u_meter[pz2].anzahl;
		for pz := 1 to 8 do for pz2 := 1 to 8 do cassy_werte_vorb_zaehlen[pz][pz2] := pakmessx.cassy_werte[pz].daten_zaehlen[pz2].anzahl;
		GenaueExceptions := PAKMAEinstellungenForm.rGenaueExceptions.Checked;
		AutoCassySOK := pakmessX.AutoCassySOK;
	end;
	speichern := datei_speicherbar(dateiname, ueberschreiben);
	if speichern = id_ok then
	begin
		assignfile(datei, dateiname);
		rewrite(datei, projekt_header_size);
		recsize := projekt_header_size;
		blockwrite(datei, projekt_header, 1);
		speichere_block(datei, @projekt_daten, sizeof(rprojekt_daten));
		speichere_daten_editor(datei);
		speichere_daten_range(datei);
		speichere_daten_graph(datei);
		speichere_daten_messdaten(datei);
		check_alle_bilder_id;

		speichere_daten_alle_ausgabefenster;{&SB43: geändert}

    for pz := 0 to pakmaform.ausgaben^.Count - 1 do if (tgedit(pakmaform.ausgaben^.items^[pz]).bild_status <> id_bild_keines) and (tgedit(pakmaform.ausgaben^.items^[pz]).bild_gespeichert = id_bild_master) then
				datei_anhaengen(datei, td + '\bild' + stri(tgedit(pakmaform.ausgaben^.items^[pz]).ausgabe_nr) + '.tmp');

    if projekt_daten.kern_compiliert <> id_nicht_compiliert then datei_anhaengen(datei, td + '\kern.exe');
		for pz := 1 to 4 do if serielle_werte[pz].daten[1].anzahl <> 0 then
			begin
				speichere_block(datei, @serielle_werte[pz].daten[1].werte[0], serielle_werte[pz].daten[1].anzahl * sizeof(Real48));
			end;
		if projekt_daten.visedit then datei_anhaengen(datei, td + '\' + getnamewithoutextfromfile(dateiname) + '.ved');
		{Hier jetzt evtl. Unterdaten abspeichern}

		for pz := 1 to 4 do for pz2 := 2 to 8 do if serielle_werte[pz].daten[pz2].anzahl <> 0 then
				begin
					speichere_block(datei, @serielle_werte[pz].daten[pz2].werte[0], serielle_werte[pz].daten[pz2].anzahl * sizeof(Real48));
				end;

		for pz := 1 to projekt_daten.import_werte_spaltenanzahl do
		begin
			for pz2 := 1 to 8 do import_werte_vorb[pz2] := import_werte.spalten[pz].daten[pz2].anzahl;
			speichere_block(datei, @import_werte_vorb, sizeof(rimport_werte_vorb));
			for pz2 := 1 to 8 do if import_werte.spalten[pz].daten[pz2].anzahl <> 0 then
				begin
					speichere_block(datei, @import_werte.spalten[pz].daten[pz2].werte[0], import_werte.spalten[pz].daten[pz2].anzahl * sizeof(Real48));
				end;
		end;
		datei_anhaengen(datei, td+'\kern.pas');
		Projekt_Daten.bemerkungen_seek := FilePos(Datei) * recsize;
		datei_anhaengen(datei, td+'\Bemerkungen.txt');
		TempBitmap := TBitmap.Create;
		with TempBitmap do
		begin
			Width := 200;
			if pakmaform.alttopausgabe = -1 then
			begin
				Height := 148;
				Canvas.Brush.Color := clWhite;
				Canvas.Pen.Color := clWhite;
				Canvas.Font.Color := clBlack;
				Canvas.Rectangle(0, 0, 200, 148);
				Canvas.TextOut((200 - Canvas.TextWidth('Kein Ausgabefenster!')) div 2, (148 - Canvas.TextHeight('Kein Ausgabefenster!')) div 2, 'Kein Ausgabefenster!');
			end
			else
			begin
				Ausgabefenster := TGEdit(Pakmaform.Ausgaben.Items[Pakmaform.alttopausgabe]);
				Height := Round(200 * Ausgabefenster.ClientHeight / Ausgabefenster.ClientWidth);
				Ausgabefenster.Loesche_markierungen;
				if Ausgabefenster.zwischenspeichern = False then
				begin
					Ausgabefenster.zwischenspeichern := True;
					Ausgabefenster.oldwidth := 0;
					Ausgabefenster.oldheight := 0;
					Ausgabefenster.formresize(Pakmaform);
					Canvas.CopyRect(Rect(0, 0, Width, Height), Ausgabefenster.Animations_Canvas, Rect(0, 0, Ausgabefenster.ClientWidth, Ausgabefenster.ClientHeight));
					Ausgabefenster.zwischenspeichern := False;
					Ausgabefenster.oldwidth := 0;
					Ausgabefenster.oldheight := 0;
					Ausgabefenster.formresize(Pakmaform);
				end
				else Canvas.CopyRect(Rect(0, 0, Width, Height), Ausgabefenster.Animations_Canvas, Rect(0, 0, Ausgabefenster.ClientWidth, Ausgabefenster.ClientHeight));
			end;
		end;
		TempBitmap.SaveToFile(td + '\Vorschau_.bmp');
		TempBitmap.Free;
		Komprimiere(td + '\Vorschau_.bmp', td + '\Vorschau_.tmp');
		datei_loeschen(td + '\Vorschau_.bmp');
		datei_anhaengen(datei, td + '\Vorschau_.tmp');
		datei_loeschen(td + '\Vorschau_.tmp');
		for pz := 1 to 4 do for pz2 := 1 to 8 do if seriellemaus_werte[pz].daten[pz2].anzahl <> 0 then
			speichere_block(datei, @seriellemaus_werte[pz].daten[pz2].werte[0], seriellemaus_werte[pz].daten[pz2].anzahl * sizeof(TPoint));
		for pz := 1 to 8 do for pz2 := 1 to 8 do if cassy_werte[pz].daten_u_meter[pz2].anzahl <> 0 then
			speichere_block(datei, @cassy_werte[pz].daten_u_meter[pz2].werte[0], cassy_werte[pz].daten_u_meter[pz2].anzahl * sizeof(pakmessx.tCassyValue));
		for pz := 1 to 8 do for pz2 := 1 to 8 do if cassy_werte[pz].daten_zaehlen[pz2].anzahl <> 0 then
			speichere_block(datei, @cassy_werte[pz].daten_zaehlen[pz2].werte[0], cassy_werte[pz].daten_zaehlen[pz2].anzahl * sizeof(pakmessx.tCassyValue));

		reset(datei, 1);
		projekt_header.dateigroesse := filesize(datei);
		reset(datei, projekt_header_size);
		recsize := projekt_header_size;
		blockwrite(datei, projekt_header, 1);
		speichere_block(datei, @projekt_daten, sizeof(rprojekt_daten));
		closefile(datei);
		speichere_projekt := id_ok;
		datei_version := pakma_version;
	end
	else speichere_projekt := speichern;
end;

function lade_projekt(dateiname: shortstring; zeige_was_zuerst_laden_dialog: Boolean): Byte;
var
	datei: file;
	msg: tmessage;
	temp_pos: Longint;
	laden: Boolean;
	zeiger: pointer;
	pz, pz2, pz3, was_zuerst_laden_antwort: Longint;
	import_werte_vorb: rimport_werte_vorb;
	Autofunktionen, Aut: String;
	Source: TextFile;
	procedure lade_daten_alle_ausgabefenster;
	var
		pz: Byte;
	begin
		{    fenster:=new(pcollectionx,init);}
		if projekt_daten.ausgabefenster_anzahl <> 0 then for pz := 1 to projekt_daten.ausgabefenster_anzahl do lade_daten_ausgabefenster(datei);
	end;
	procedure lade_alle_bilder;
	var
		pz: Byte;
		fullfilename: array[0..255] of Char;
		bild_id_array: array[1..20] of String[250];
		tempdatei: file;
		bild_datei_datum, temp_long: Longint;
		check_pal: Boolean;
	begin
		for pz := 1 to 20 do bild_id_array[pz] := '';
		for pz := 0 to projekt_daten.ausgabefenster_anzahl - 1 do if tgedit(pakmaform.ausgaben^.items^[pz]).bild_status <> id_bild_keines then
			begin
				if bild_id_array[tgedit(pakmaform.ausgaben^.items^[pz]).bild_id] = '' then
				begin
					datei_abtrennen(datei, td + '\bild' + stri(tgedit(pakmaform.ausgaben^.items^[pz]).ausgabe_nr) + '.tmp');
					strpcopy(fullfilename, td + '\bild' + stri(tgedit(pakmaform.ausgaben^.items^[pz]).ausgabe_nr) + '.tmp');
					bild_id_array[tgedit(pakmaform.ausgaben^.items^[pz]).bild_id] := td + '\bild' + stri(tgedit(pakmaform.ausgaben^.items^[pz]).ausgabe_nr) + '.tmp';
				end
				else
				begin
					strpcopy(fullfilename, bild_id_array[tgedit(pakmaform.ausgaben^.items^[pz]).bild_id]);
					datei_kopieren(bild_id_array[tgedit(pakmaform.ausgaben^.items^[pz]).bild_id], td + '\bild' + stri(tgedit(pakmaform.ausgaben^.items^[pz]).ausgabe_nr) + '.tmp');
				end;
				check_pal := False;
				entkomprimiere(strpas(fullfilename), td + '\bild' + stri(tgedit(pakmaform.ausgaben^.items^[pz]).ausgabe_nr) + '.bmp');
				tgedit(pakmaform.ausgaben^.items^[pz]).bild_bitmap := tbitmap.Create;
				if tgedit(pakmaform.ausgaben^.items^[pz]).bild_typ = id_bild_bmp then with tgedit(pakmaform.ausgaben^.items^[pz]) do
				begin
					tgedit(pakmaform.ausgaben^.items^[pz]).bild_bitmap.loadfromfile(td + '\bild' + stri(tgedit(pakmaform.ausgaben^.items^[pz]).ausgabe_nr) + '.bmp');
					tgedit(pakmaform.ausgaben^.items^[pz]).bild_bitmap.PixelFormat := pf32bit;
				end;
				if tgedit(pakmaform.ausgaben^.items^[pz]).bild_typ = id_bild_gif then with tgedit(pakmaform.ausgaben^.items^[pz]) do messagebeep(0);
				datei_loeschen(td + '\bild' + stri(tgedit(pakmaform.ausgaben^.items^[pz]).ausgabe_nr) + '.bmp');
				{		  	tgedit(pakmaform.ausgaben^.items^[pz]).hintergrundbild_erstellen;}
			end;
	end;
begin
	if cEvaluation then Pakmaform.ShowBMPDialog;
	if not fileexists(dateiname) then lade_projekt := id_datei_nicht_gefunden
	else
	begin
		projekt_laedt_gerade := True;{&SB47: neu}

		laedt_gerade := True;
		laden := True;
		assignfile(datei, dateiname);
		reset(datei, projekt_header_size);
		recsize := projekt_header_size;
		blockread(datei, projekt_header, 1);
		closefile(datei);
		laden := check_dateigroesse(dateiname, projekt_header.dateigroesse);
		reset(datei, projekt_header_size);
		recsize := projekt_header_size;
		blockread(datei, projekt_header, 1);
		if not laden then lade_projekt := id_falsche_dateigroesse;
		if laden then
		begin
			laden := check_dateityp(projekt_header.pakmaname, 'Pakma-Projekt');
			if not laden then lade_projekt := id_falscher_dateityp;
		end;
		if laden then
		begin
			check_version(projekt_header.version);
			lade_puffer := new(ppuffer);

			aendern_gr := False;{&SB37: neu}

			projekt_daten := pprojekt_daten(lade_block(datei))^;

			with hauptf_rect do
			begin
				left := projekt_daten.x;
				top := projekt_daten.y;
				if not projekt_neuer_als(4,0) then
				begin
					Width := projekt_daten.breite + 4;
					Height := projekt_daten.hoehe + pakmaform.speedpanel.Height + 3;
				end
				else
				begin
					Width := projekt_daten.breite;
					Height := projekt_daten.hoehe;
        end;
				zoomed := projekt_daten.zoomed;
			end;
			with pakmaform do
			begin
				if pakmaform.windowstate <> wsnormal then showwindow(pakmaform.Handle, SW_restore);
        if hauptf_rect.Width > 0 then
        begin
					pakmaform.setbounds(hauptf_rect.left, hauptf_rect.top, hauptf_rect.Width, hauptf_rect.Height);
					if hauptf_rect.zoomed then showwindow(pakmaform.handle, sw_showmaximized);
				end;
				if projekt_neuer_als(4.4,14) then
				begin
					pakglob.startf_rect := projekt_daten.startf_rect;
					pakglob.rangef_rect := projekt_daten.rangef_rect;
					if not projekt_neuer_als(4.8, 4) then
					begin
						pakglob.startf_rect.Width := 578;
						pakglob.startf_rect.Height := 200;
						pakglob.rangef_rect.Width := 578;
						pakglob.rangef_rect.Height := 200;
					end;
					pakglob.editor_rect := projekt_daten.editor_rect;
				end
				else
				begin
					startf_rect.left := 0;
					startf_rect.top := 120;
					rangef_rect.left := 0;
					rangef_rect.top := 100;
					editor_rect.left := 20;
					editor_rect.top := 10;
					editor_rect.Width := 378;
					editor_rect.Height := 310;
				end;
				if projekt_neuer_als(4.4,21) then
				begin
					pakmaform.editor_befehle := projekt_daten.editor_befehle;
					pakmaform.editor_normale_befehle := projekt_daten.editor_normale_befehle;
					pakmaform.editor_mess_befehle := projekt_daten.editor_mess_befehle;
					pakmaform.editor_variablen := projekt_daten.editor_variablen;
				end
				else
				begin
					pakmaform.editor_befehle := False;
					pakmaform.editor_normale_befehle := True;
					pakmaform.editor_mess_befehle := False;
					pakmaform.editor_variablen := True;
				end;
				if projekt_neuer_als(4.4,18) then pakmaform.mgraphendatenimmerzeichnen.Checked := projekt_daten.graphendatenimmerzeichnen
				else pakmaform.mgraphendatenimmerzeichnen.Checked := False;
				pakmaform.mgraphendatenimmerzeichnen_runtime.Checked := pakmaform.mgraphendatenimmerzeichnen.Checked;
				was_zuerst_laden_antwort := mrOk;
				if projekt_neuer_als(4.4,0) then
				begin
					if not projekt_daten.visedit then projekt_daten.was_zuerst_laden := cspakma;
					if projekt_daten.was_zuerst_laden = csfragen then if visedit_vorhanden then
						begin
							if zeige_was_zuerst_laden_dialog then
							begin
								was_zuerst_ladenform.lprojekt.Caption := 'Projekt: ' + dateiname;
								was_zuerst_laden_antwort := was_zuerst_ladenform.showmodal;
							end
							else
							begin
								if oeffnenform.rpakma_zuerst_laden.Checked then was_zuerst_laden_antwort := mrOk;
								if oeffnenform.rvisedit_zuerst_laden.Checked then was_zuerst_laden_antwort := mrCancel;
							end;
						end;
					if projekt_daten.was_zuerst_laden = csvisedit then was_zuerst_laden_antwort := mrCancel;
					if was_zuerst_laden_antwort = mrCancel then pakmaform.WindowState := wsminimized;
				end;
{				if hauptf_rect.zoomed then showwindow(Handle,SW_ShowMaximized)
				else setwindowpos(handle,handle,left,top,width,height,swp_nozorder);}
				if projekt_neuer_als(4.2,0) then
				begin
					pakmaform.projektoptionen.kern_compiliert := projekt_daten.kern_compiliert;
					sgeschwindigkeit.position := maximum(1,projekt_daten.reproschieber);
				end
				else
				begin
					pakmaform.projektoptionen.kern_compiliert := id_nicht_compiliert;
					sgeschwindigkeit.position := 20;
				end;

				if projekt_neuer_als(4.4,0) then
				begin
					pakmaform.projektoptionen.visedit := projekt_daten.visedit;
					pakmaform.projektoptionen.was_zuerst_laden := projekt_daten.was_zuerst_laden;
				end
				else
				begin
					pakmaform.projektoptionen.visedit := False;
					pakmaform.projektoptionen.was_zuerst_laden := cspakma;
				end;
				if projekt_neuer_als(4.6,13) then
				begin
					gitteranzeigen := projekt_daten.gitteranzeigen;
					gitterfarbe := projekt_daten.gitterfarbe;
					gitterposition := projekt_daten.gitterposition;
					gitterursprungx := projekt_daten.gitterursprungx;
					gitterursprungy := projekt_daten.gitterursprungy;
					gitterweite := projekt_daten.gitterweite;
				end
				else Pakmaform.ResetGitter;
			end;
			if Projekt_Neuer_Als(4.9, 2) then Pakglob.editorX_rect := Projekt_Daten.editorX_rect
			else
			begin
				editorX_rect.left := 20;
				editorX_rect.top := 30;
				editorX_rect.Width := 378;
				editorX_rect.Height := 290;
			end;
			if Projekt_Neuer_Als(4.9, 28) then Pakglob.editorX_ActivePage := Projekt_Daten.editorX_ActivePage
			else Pakglob.editorX_ActivePage := 0;
			lade_daten_editor(datei);
			lade_daten_range(datei);
			lade_daten_graph(datei, False);
			lade_daten_messdaten(datei);
			lade_daten_alle_ausgabefenster;
			lade_alle_bilder;

			if projekt_neuer_als(4.2,0) then
			begin
				compiliert := projekt_daten.kern_compiliert;
				if projekt_daten.kern_compiliert <> id_nicht_compiliert then
				begin
					datei_abtrennen(datei, td + '\kern.exe');
					dec(projekt_header.unterdaten_anzahl);
				end;
			end
			else projekt_daten.kern_compiliert := id_nicht_compiliert;

			if projekt_neuer_als(4.3,0) then
			begin
				for pz := 1 to 4 do
				begin
					if projekt_daten.serielle_werte[pz] <> 0 then
					begin
						zeiger := lade_block(datei);
						dec(projekt_header.unterdaten_anzahl);
						serielle_werte[pz].daten[1].anzahl := projekt_daten.serielle_werte[pz];
						new(serielle_werte[pz].daten[1].werte);
						for pz3 := 0 to serielle_werte[pz].daten[1].anzahl - 1 do serielle_werte[pz].daten[1].werte[pz3] := pwertarray(zeiger)[pz3];
					end
					else serielle_werte[pz].daten[1].anzahl := 0
				end;
			end
			else for pz := 1 to 4 do serielle_werte[pz].daten[1].anzahl := 0;

			if projekt_neuer_als(4.4,0) then
			begin
				if projekt_daten.visedit then
				begin
					datei_abtrennen(datei, td + '\' + getnamewithoutextfromfile(dateiname) + '.ved');
					dec(projekt_header.unterdaten_anzahl);
				end;
			end;

			if projekt_neuer_als(4.4,20) then
			begin
				for pz := 1 to 4 do for pz2 := 2 to 8 do
					begin
						if projekt_daten.serielle_werte_vorb[pz][pz2] <> 0 then
						begin
							zeiger := lade_block(datei);
							dec(projekt_header.unterdaten_anzahl);
							serielle_werte[pz].daten[pz2].anzahl := projekt_daten.serielle_werte_vorb[pz][pz2];
							new(serielle_werte[pz].daten[pz2].werte);
							for pz3 := 0 to serielle_werte[pz].daten[pz2].anzahl - 1 do serielle_werte[pz].daten[pz2].werte[pz3] := pwertarray(zeiger)[pz3];
						end
						else serielle_werte[pz].daten[pz2].anzahl := 0
					end;
			end
			else for pz := 1 to 4 do for pz2 := 2 to 8 do serielle_werte[pz].daten[pz2].anzahl := 0;

			if projekt_neuer_Als(4.4,13) then
			begin
				case projekt_daten.ablauf of
					id_start_original: pakmaform.boriginal.down := True;
					id_start_repro: pakmaform.breproduktion.down := True;
					id_start_modell: pakmaform.bmodell.down := True;
				end;
				was_erneut_starten := projekt_daten.ablauf;
			end
			else
			begin
				pakmaform.breproduktion.down := True;
				was_erneut_starten := id_start_repro;
			end;

			if projekt_neuer_als(4.5,8) then
			begin
				import_werte.spaltenanzahl := projekt_daten.import_werte_spaltenanzahl;
				for pz := 1 to projekt_daten.import_werte_spaltenanzahl do
				begin
					zeiger := lade_block(datei);
					dec(projekt_header.unterdaten_anzahl);
					for pz2 := 1 to 8 do import_werte_vorb[pz2] := pimport_werte_vorb(zeiger)^[pz2];
					for pz2 := 1 to 8 do if import_werte_vorb[pz2] <> 0 then
						begin
							zeiger := lade_block(datei);
							dec(projekt_header.unterdaten_anzahl);
							import_werte.spalten[pz].daten[pz2].anzahl := import_werte_vorb[pz2];
							new(import_werte.spalten[pz].daten[pz2].werte);
							for pz3 := 0 to import_werte.spalten[pz].daten[pz2].anzahl - 1 do import_werte.spalten[pz].daten[pz2].werte[pz3] := pwertarray(zeiger)[pz3];
						end
					else import_werte.spalten[pz].daten[pz2].anzahl := 0
				end;
			end
			else
			begin
				import_werte.spaltenanzahl := 0;
				for pz := 1 to max_import_spalten do for pz2 := 1 to 8 do import_werte.spalten[pz].daten[pz2].anzahl := 0;
			end;
			if projekt_neuer_als(4.9, 7) then
			begin
				datei_abtrennen(datei, td+'\kern.pas');
				dec(projekt_header.unterdaten_anzahl);
			end;

			if projekt_neuer_als(4.9, 11) then
			begin
			pakmaform.mgraphendatenimmeraktualisieren.Checked := projekt_daten.graphendatenimmeraktualisieren;
				datei_abtrennen(datei, td + '\Bemerkungen.txt');
				datei_abtrennen(datei, td + '\Vorschau_.tmp');
				datei_loeschen(td + '\Vorschau_.tmp');
				dec(projekt_header.unterdaten_anzahl, 2);
			end
			else pakmaform.mgraphendatenimmeraktualisieren.Checked := True;

			if projekt_neuer_als(4.91,3) then
			begin
				for pz := 1 to 4 do for pz2 := 1 to 8 do
					begin
						if projekt_daten.seriellemaus_werte_vorb[pz][pz2] <> 0 then
						begin
							zeiger := lade_block(datei);
							dec(projekt_header.unterdaten_anzahl);
							seriellemaus_werte[pz].daten[pz2].anzahl := projekt_daten.seriellemaus_werte_vorb[pz][pz2];
							new(seriellemaus_werte[pz].daten[pz2].werte);
							for pz3 := 0 to seriellemaus_werte[pz].daten[pz2].anzahl - 1 do seriellemaus_werte[pz].daten[pz2].werte[pz3] := ppointarray(zeiger)[pz3];
						end
						else seriellemaus_werte[pz].daten[pz2].anzahl := 0
					end;
			end
			else for pz := 1 to 4 do for pz2 := 1 to 8 do seriellemaus_werte[pz].daten[pz2].anzahl := 0;

			if projekt_neuer_als(4.92, 2) then
			begin
				PAKMAEinstellungenForm.rGenaueExceptions.Checked := projekt_daten.GenaueExceptions;
				PAKMAEinstellungenForm.rUngenaueExceptions.Checked := not projekt_daten.GenaueExceptions;
			end
			else
			begin
				PAKMAEinstellungenForm.rGenaueExceptions.Checked := True;
				PAKMAEinstellungenForm.rUngenaueExceptions.Checked := False;
			end;

			if projekt_neuer_als(4.92,11) then
			begin
				for pz := 1 to 8 do for pz2 := 1 to 8 do
				begin
					if projekt_daten.cassy_werte_vorb_u_meter[pz][pz2] <> 0 then
					begin
						zeiger := lade_block(datei);
						dec(projekt_header.unterdaten_anzahl);
						cassy_werte[pz].daten_u_meter[pz2].anzahl := projekt_daten.cassy_werte_vorb_u_meter[pz][pz2];
						new(cassy_werte[pz].daten_u_meter[pz2].werte);
						for pz3 := 0 to cassy_werte[pz].daten_u_meter[pz2].anzahl - 1 do cassy_werte[pz].daten_u_meter[pz2].werte[pz3] := PCassyArray(zeiger)[pz3];
					end
					else cassy_werte[pz].daten_u_meter[pz2].anzahl := 0
				end;
				for pz := 1 to 8 do for pz2 := 1 to 8 do
				begin
					if projekt_daten.cassy_werte_vorb_zaehlen[pz][pz2] <> 0 then
					begin
						zeiger := lade_block(datei);
						dec(projekt_header.unterdaten_anzahl);
						cassy_werte[pz].daten_zaehlen[pz2].anzahl := projekt_daten.cassy_werte_vorb_zaehlen[pz][pz2];
						new(cassy_werte[pz].daten_zaehlen[pz2].werte);
						for pz3 := 0 to cassy_werte[pz].daten_zaehlen[pz2].anzahl - 1 do cassy_werte[pz].daten_zaehlen[pz2].werte[pz3] := PCassyArray(zeiger)[pz3];
					end
					else cassy_werte[pz].daten_zaehlen[pz2].anzahl := 0
				end;
			end
			else
			begin
				for pz := 1 to 8 do for pz2 := 1 to 8 do cassy_werte[pz].daten_u_meter[pz2].anzahl := 0;
				for pz := 1 to 8 do for pz2 := 1 to 8 do cassy_werte[pz].daten_zaehlen[pz2].anzahl := 0;
			end;

			if projekt_neuer_als(4.92,12) then pakmessx.AutoCassySOK := projekt_daten.AutoCassySOK else pakmessx.AutoCassySOK := False;

			if was_zuerst_laden_antwort = mrCancel then pakmaform.visedit_laden;

			for pz := 1 to projekt_header.unterdaten_anzahl do lade_block(datei);
			{Unterdaten laden: nur wegen Aufwärtskompatibilität}

			dispose(lade_puffer);
		end;
		closefile(datei);

		erstelle_datei(editor_wrkfile);{&SB103: neu}
		erstelle_datei(kernprogramm_editorfile);
		erstelle_datei(var_datfile);
		erstelle_datei(range_datfile);

		write_wrkfile;{&SB90: neu}

		autofunktionen := '{P   1}{Editor-Einstellungen=I1K1S1A1F1}';
		assignfile(Source, editor_wrkfile);{&CK27:Prozedur erweitert / Anfang}
		{$I-} reset(Source);{$I+}
		if ioresult = 0 then
		begin
			repeat
				readln(Source, aut);
				if pos('Editor-Einstellungen', aut) > 0 then autofunktionen := aut;
			until (COPY(aut, 3,4) > '   1') or EOF(Source);
			closefile(Source);
		end;{&CK27:Ende}
		create_wrk(NIL, autofunktionen);


		laedt_gerade := False;

		if projekt_daten.ausgabefenster_anzahl <> 0 then aendere_hauptmenue(id_menue_ausgaben);

		if laden then
		begin
			with projekt_daten do
			begin
				pakmaform.global_zwischenspeichern := not zwischenspeichern;
				pakmaform.zwischenspeichern_umschalten;
			end;

			for pz := projekt_daten.ausgabefenster_anzahl downto 1 do
			begin
				tgedit(pakmaform.ausgaben^.items^[pz - 1]).bringtofront;
				//				tgedit(pakmaform.ausgaben^.items^[pz-1]).formresize(tgedit(pakmaform.ausgaben^.items^[pz-1]));

				tgedit(pakmaform.ausgaben^.items^[pz - 1]).loesche_zwischenspeicherbild(tgedit(pakmaform.ausgaben^.items^[pz - 1]).hintergrund_canvas, True);{&SB52b: neu}

				//				tgedit(pakmaform.ausgaben^.items^[pz-1]).show;

				if tgedit(pakmaform.ausgaben^.items^[pz - 1]).fenster_status = sw_showmaximized then showwindow(tgedit(pakmaform.ausgaben^.items^[pz - 1]).handle,
						tgedit(pakmaform.ausgaben^.items^[pz - 1]).fenster_status);
				{&SB63c: neu}
			end;

			if not projekt_daten.zwischenspeichern and (projekt_daten.ausgabefenster_anzahl = 1) then tgedit(pakmaform.ausgaben^.items^[0]).redraw(True);
			{&SB50b: neu}

			//			projekt_laedt_gerade:=false; {&SB47: neu}
			lade_projekt := id_ok;
		end

		//		else projekt_laedt_gerade:=false; {&SB47: neu}
	end;
end;

function speichere_ausgabefenster(dateiname: shortstring; fenster: tgedit; ueberschreiben: Boolean): Byte;
var
	datei: file;
	ergebnis, pz: Word;
  speichern: Byte;
  Ausgabefenster_Erweiterungen: RAusgabefenster_Erweiterungen;
begin
	if cEvaluation then
	begin
		MessageDlg('Das Speichern von Ausgabefenstern als Modul ist mit ' + PAKMAName + ' leider nicht möglich.', mtInformation, [mbOK], 0);
		exit;
	end;
	with projekt_header do
  begin
    pakmaname := 'Pakma-Ausgabefenster';
		version := pakma_version;
    dateigroesse := 0;{wird später ermittelt und korrigiert}
		unterdaten_anzahl := 1;{Aufwärtskompatibilität}
  end;
  speichern := datei_speicherbar(dateiname, ueberschreiben);
  if speichern = id_ok then
  begin
    assignfile(datei, dateiname);
    rewrite(datei, projekt_header_size);
		recsize := projekt_header_size;
		blockwrite(datei, projekt_header, 1);
		speichere_daten_ausgabefenster(datei, fenster);
		if fenster.bild_status <> id_bild_keines then datei_anhaengen(datei, td + '\bild' + stri(fenster.ausgabe_nr) + '.tmp');
		speichere_daten_graph(datei);

		with Ausgabefenster_Erweiterungen do
		begin
			Build := Pakma_Build;
		end;
		Speichere_Block(Datei, @Ausgabefenster_Erweiterungen, SizeOf(RAusgabefenster_Erweiterungen));
		{Hier jetzt evtl. Unterdaten abspeichern}

		reset(datei, 1);
		projekt_header.dateigroesse := filesize(datei);
		reset(datei, projekt_header_size);
		blockwrite(datei, projekt_header, 1);
		closefile(datei);
		speichere_ausgabefenster := id_ok;
	end
	else speichere_ausgabefenster := speichern;
end;

function lade_ausgabefenster(dateiname: shortstring; var fenster: tgedit): Byte;
var
	datei: file;
	msg: tmessage;
	temp_pos, temp_long, blockgroesse: Longint;
	laden, check_pal: Boolean;
	zeiger: pointer;
	fullfilename: array[0..255] of Char;
	pz, pz2, NeueEbenenAnzahl: integer;
	Ausgabefenster_Erweiterungen: RAusgabefenster_Erweiterungen;
begin
	if not fileexists(dateiname) then lade_ausgabefenster := id_datei_nicht_gefunden
	else
	begin
		laden := True;
		assignfile(datei, dateiname);
		reset(datei, projekt_header_size);
		recsize := projekt_header_size;
		blockread(datei, projekt_header, 1);
		Projekt_Daten.Build := 1;
		laden := check_dateigroesse(dateiname, projekt_header.dateigroesse);
		if not laden then lade_ausgabefenster := id_falsche_dateigroesse;
		if laden then
		begin
			laden := check_dateityp(projekt_header.pakmaname, 'Pakma-Ausgabefenster');
			if not laden then lade_ausgabefenster := id_falscher_dateityp;
		end;
		if laden then
		begin
			check_version(projekt_header.version);
			lade_puffer := new(ppuffer);
			fenster := lade_daten_ausgabefenster(datei);
			if fenster.bild_status <> id_bild_keines then
			begin
				datei_abtrennen(datei, td + '\bild' + stri(fenster.ausgabe_nr) + '.tmp');
				strpcopy(fullfilename, td + '\bild' + stri(fenster.ausgabe_nr) + '.tmp');
				entkomprimiere(td + '\bild' + stri(fenster.ausgabe_nr) + '.tmp', td + '\bild' + stri(fenster.ausgabe_nr) + '.bmp');
				check_pal := False;
				fenster.bild_bitmap := tbitmap.Create;
				if fenster.bild_typ = id_bild_bmp then with fenster do
				begin
					fenster.bild_bitmap.loadfromfile(td + '\bild' + stri(fenster.ausgabe_nr) + '.bmp');
					fenster.bild_bitmap.PixelFormat := pf32bit;
				end;
				if fenster.bild_typ = id_bild_gif then with fenster do messagebeep(0);
				datei_loeschen(td + '\bild' + stri(fenster.ausgabe_nr) + '.bmp');

				{		  	fenster.hintergrundbild_erstellen;}
      end;
      case fenster.GrafDatLaden of
      	0: Lade_Block(Datei);
				1: lade_daten_graph(datei, True);
				2: lade_daten_graph(datei, False);
      end;

      for pz := 1 to projekt_header.unterdaten_anzahl do lade_block(datei);
      {Unterdaten laden: nur wegen Aufwärtskompatibilität}

      dispose(lade_puffer);
      Ebenenform.Update;
      Ebenenform.cEbenenGruppeClick(nil);
		end;
    closefile(datei);
		if laden then lade_ausgabefenster := id_ok;
	end;
end;

function speichere_editor(dateiname: shortstring; ueberschreiben: Boolean): Byte;
var 
  datei: file;
	ergebnis: Word;
  speichern: Byte;
begin
	if cEvaluation then
	begin
		MessageDlg('Das Speichern des Kernprogramms als Modul ist mit ' + PAKMAName + ' leider nicht möglich.', mtInformation, [mbOK], 0);
		exit;
	end;
	with projekt_header do
  begin
		pakmaname := 'Pakma-Kernprogramm';
    version := pakma_version;
    dateigroesse := 0;{wird später ermittelt und korrigiert}
    unterdaten_anzahl := 0;{Aufwärtskompatibilität}
  end;
  speichern := datei_speicherbar(dateiname, ueberschreiben);
  if speichern = id_ok then
  begin
    assignfile(datei, dateiname);
		rewrite(datei, projekt_header_size);
    recsize := projekt_header_size;
    blockwrite(datei, projekt_header, 1);
    speichere_daten_editor(datei);

    {Hier jetzt evtl. Unterdaten abspeichern}

    reset(datei, 1);
    projekt_header.dateigroesse := filesize(datei);
		reset(datei, projekt_header_size);
		blockwrite(datei, projekt_header, 1);
    closefile(datei);
		speichere_editor := id_ok;
  end
  else speichere_editor := speichern;
end;


function lade_editor(dateiname: shortstring): Byte;
var
  datei: file;
  msg: tmessage;
  temp_pos: Longint;
  laden: Boolean;
  zeiger: pointer;
  fullfilename: array[0..255] of Char;
  pz: Word;
begin
	if not fileexists(dateiname) then lade_editor := id_datei_nicht_gefunden
  else
  begin
    laden := True;
    assignfile(datei, dateiname);
    reset(datei, projekt_header_size);
    recsize := projekt_header_size;
    blockread(datei, projekt_header, 1);
    laden := check_dateigroesse(dateiname, projekt_header.dateigroesse);
		if not laden then lade_editor := id_falsche_dateigroesse;
    if laden then
    begin
			laden := check_dateityp(projekt_header.pakmaname, 'Pakma-Kernprogramm');
      if not laden then lade_editor := id_falscher_dateityp;
    end;
    if laden then
    begin
      check_version(projekt_header.version);
      lade_puffer := new(ppuffer);
			lade_daten_editor(datei);

      for pz := 1 to projekt_header.unterdaten_anzahl do lade_block(datei);
      {Unterdaten laden: nur wegen Aufwärtskompatibilität}

      dispose(lade_puffer);
		end;
    closefile(datei);
    if laden then lade_editor := id_ok;
	end;
end;

function speichere_range(dateiname: shortstring; ueberschreiben: Boolean): Byte;
var 
  datei: file;
  ergebnis: Word;
  speichern: Byte;
begin
	if cEvaluation then
	begin
		MessageDlg('Das Speichern der Bereichsgrenzen als Modul ist mit ' + PAKMAName + ' leider nicht möglich.', mtInformation, [mbOK], 0);
		exit;
	end;
	with projekt_header do
  begin
    pakmaname := 'Pakma-Bereichsgrenzen';
    version := pakma_version;
    dateigroesse := 0;{wird später ermittelt und korrigiert}
		unterdaten_anzahl := 0;{Aufwärtskompatibilität}
  end;
  speichern := datei_speicherbar(dateiname, ueberschreiben);
  if speichern = id_ok then
  begin
    assignfile(datei, dateiname);
    rewrite(datei, projekt_header_size);
    recsize := projekt_header_size;
    blockwrite(datei, projekt_header, 1);
		speichere_daten_range(datei);

    {Hier jetzt evtl. Unterdaten abspeichern}

    reset(datei, 1);
    projekt_header.dateigroesse := filesize(datei);
    reset(datei, projekt_header_size);
    blockwrite(datei, projekt_header, 1);
    closefile(datei);
		speichere_range := id_ok;
  end
  else speichere_range := speichern;
end;


function lade_range(dateiname: shortstring): Byte;
var 
	datei: file;
  msg: tmessage;
	temp_pos: Longint;
  laden: Boolean;
	zeiger: pointer;
  fullfilename: array[0..255] of Char;
  pz: Word;
begin
  if not fileexists(dateiname) then lade_range := id_datei_nicht_gefunden
  else
  begin
		laden := True;
    assignfile(datei, dateiname);
    reset(datei, projekt_header_size);
    recsize := projekt_header_size;
    blockread(datei, projekt_header, 1);
    laden := check_dateigroesse(dateiname, projekt_header.dateigroesse);
    if not laden then lade_range := id_falsche_dateigroesse;
    if laden then
    begin
			laden := check_dateityp(projekt_header.pakmaname, 'Pakma-Bereichsgrenzen');
      if not laden then lade_range := id_falscher_dateityp;
    end;
		if laden then
    begin
      check_version(projekt_header.version);
      lade_puffer := new(ppuffer);
      lade_daten_range(datei);

      for pz := 1 to projekt_header.unterdaten_anzahl do lade_block(datei);
			{Unterdaten laden: nur wegen Aufwärtskompatibilität}

      dispose(lade_puffer);
    end;
		closefile(datei);
    if laden then lade_range := id_ok;
  end;
end;

function speichere_messdaten(dateiname: shortstring; ueberschreiben: Boolean): Byte;
var
  datei: file;
  ergebnis: Word;
	speichern: Byte;
begin
  with projekt_header do
  begin
    pakmaname := 'Pakma-Meßdaten';
		version := pakma_version;
    dateigroesse := 0;{wird später ermittelt und korrigiert}
    unterdaten_anzahl := 0;{Aufwärtskompatibilität}
	end;
  speichern := datei_speicherbar(dateiname, ueberschreiben);
  if speichern = id_ok then
  begin
    assignfile(datei, dateiname);
    rewrite(datei, projekt_header_size);
    recsize := projekt_header_size;
		blockwrite(datei, projekt_header, 1);
    speichere_daten_messdaten(datei);

    {Hier jetzt evtl. Unterdaten abspeichern}

    reset(datei, 1);
		projekt_header.dateigroesse := filesize(datei);
    reset(datei, projekt_header_size);
    blockwrite(datei, projekt_header, 1);
		closefile(datei);
    speichere_messdaten := id_ok;
  end
  else speichere_messdaten := speichern;
end;


function lade_messdaten(dateiname: shortstring): Byte;
var
	datei: file;
  msg: tmessage;
  temp_pos: Longint;
	laden: Boolean;
  zeiger: pointer;
  fullfilename: array[0..255] of Char;
  pz: Word;
begin
  if not fileexists(dateiname) then lade_messdaten := id_datei_nicht_gefunden
  else
	begin
    laden := True;
    assignfile(datei, dateiname);
    reset(datei, projekt_header_size);
    recsize := projekt_header_size;
    blockread(datei, projekt_header, 1);
    laden := check_dateigroesse(dateiname, projekt_header.dateigroesse);
    if not laden then lade_messdaten := id_falsche_dateigroesse;
		if laden then
		begin
      laden := check_dateityp(projekt_header.pakmaname, 'Pakma-Meßdaten');
      if not laden then lade_messdaten := id_falscher_dateityp;
    end;
    if laden then
    begin
			check_version(projekt_header.version);
      lade_puffer := new(ppuffer);
      lade_daten_messdaten(datei);{&SB39b: geändert}

      for pz := 1 to projekt_header.unterdaten_anzahl do lade_block(datei);
      {Unterdaten laden: nur wegen Aufwärtskompatibilität}

      dispose(lade_puffer);
    end;
    closefile(datei);
    if laden then lade_messdaten := id_ok;
  end;
end;

function speichere_serielle_messdaten(dateiname: shortstring; ueberschreiben: Boolean): Byte;
var
  datei: file;
  ergebnis: Word;
  speichern: Byte;
begin
  with projekt_header do
  begin
		pakmaname := 'Pakma-Serielle Meßdaten';
		version := pakma_version;
    dateigroesse := 0;{wird später ermittelt und korrigiert}
		unterdaten_anzahl := 1;{Aufwärtskompatibilität}
	end;
	speichern := datei_speicherbar(dateiname, ueberschreiben);
	if speichern = id_ok then
	begin
		assignfile(datei, dateiname);
		rewrite(datei, projekt_header_size);
		recsize := projekt_header_size;
		blockwrite(datei, projekt_header, 1);
		speichere_daten_serielle_messdaten(datei);
		speichere_daten_serielle_mausmessdaten(datei);
		{Hier jetzt evtl. Unterdaten abspeichern}

		reset(datei, 1);
		projekt_header.dateigroesse := filesize(datei);
		reset(datei, projekt_header_size);
		blockwrite(datei, projekt_header, 1);
		closefile(datei);
		speichere_serielle_messdaten := id_ok;
	end
	else speichere_serielle_messdaten := speichern;
end;

function lade_serielle_messdaten(dateiname: shortstring): Byte;
var
	datei: file;
	msg: tmessage;
	temp_pos: Longint;
	laden: Boolean;
	zeiger: pointer;
	fullfilename: array[0..255] of Char;
	pz: Word;
begin
	if not fileexists(dateiname) then lade_serielle_messdaten := id_datei_nicht_gefunden
	else
	begin
		laden := True;
		assignfile(datei, dateiname);
		reset(datei, projekt_header_size);
		recsize := projekt_header_size;
		blockread(datei, projekt_header, 1);
		laden := check_dateigroesse(dateiname, projekt_header.dateigroesse);
		if not laden then lade_serielle_messdaten := id_falsche_dateigroesse;
		if laden then
		begin
			laden := check_dateityp(projekt_header.pakmaname, 'Pakma-Serielle Meßdaten');
			if not laden then lade_serielle_messdaten := id_falscher_dateityp;
		end;
		if laden then
		begin
			check_version(projekt_header.version);
			lade_puffer := new(ppuffer);
			lade_daten_serielle_messdaten(datei);{&SB39b: geändert}
			if projekt_header.version >= 4.92 then
			begin
				lade_daten_serielle_mausmessdaten(datei);
				Dec(projekt_header.unterdaten_anzahl);
			end;

			for pz := 1 to projekt_header.unterdaten_anzahl do lade_block(datei);
			{Unterdaten laden: nur wegen Aufwärtskompatibilität}

			dispose(lade_puffer);
		end;
		closefile(datei);
		if laden then lade_serielle_messdaten := id_ok;
	end;
end;

procedure speichere_daten_editor(var datei: file);
var Kern, KernErweiterung: TStringList;
		Zaehler: Integer;
begin
	Kern := TStringList.Create;
	if FileExists(Kernprogramm_Editorfile) then
	begin
		Kern.LoadFromfile(Kernprogramm_Editorfile);
		Kern.Add('//');
		Kern.Add('//Kern-Erweiterung von ' + PAKMAName);
		Kern.Add('////Kern-Erweiterung-Initialisierung');
		if FileExists(Kernprogramm_Erweiterung_Editorfile_Init) then
		begin
			KernErweiterung := TStringList.Create;
			KernErweiterung.LoadFromFile(Kernprogramm_Erweiterung_Editorfile_Init);
			for Zaehler := 0 to KernErweiterung.Count - 1 do Kern.Add('////' + KernErweiterung.Strings[Zaehler]);
			KernErweiterung.Free;
		end;
		Kern.Add('//');
		Kern.Add('////Kern-Erweiterung-Ausgabe');
		if FileExists(Kernprogramm_Erweiterung_Editorfile_Ausgabe) then
		begin
			KernErweiterung := TStringList.Create;
			KernErweiterung.LoadFromFile(Kernprogramm_Erweiterung_Editorfile_Ausgabe);
			for Zaehler := 0 to KernErweiterung.Count - 1 do Kern.Add('//' + KernErweiterung.Strings[Zaehler]);
			KernErweiterung.Free;
		end;
	end;
	Kern.SaveToFile(TD + '\tempX.tmp');
	datei_anhaengen(datei, TD + '\tempX.tmp');
	Datei_Loeschen(TD + '\tempX.tmp');
	datei_anhaengen(datei, editor_wrkfile);
	datei_anhaengen(datei, var_datfile);
end;

procedure lade_daten_editor(var datei: file);
var Kern, KernErweiterung: TStringList;
		Zaehler, KernErweiterungPos, KernErweiterungAusgabePos: Integer;
		AutoFunktionen, aut: String;
		Source: TextFile;
begin
	datei_abtrennen(datei, TD + '\tempX.tmp');
	if FileExists(TD + '\tempX.tmp') then
	begin
		Kern := TStringList.Create;
		Kern.LoadFromFile(TD + '\tempX.tmp');
		Datei_Loeschen(TD + '\tempX.tmp');
		Zaehler := 0;
		while (Zaehler < Kern.Count) and (Gross(Copy(Kern.Strings[Zaehler], 1, 18)) <> '//KERN-ERWEITERUNG') do Inc(Zaehler);
		if Zaehler < Kern.Count then
		begin
			KernErweiterung := TStringList.Create;
			KernErweiterungPos := Zaehler - 1;
			Kern.Delete(KernErweiterungPos);
			Kern.Delete(KernErweiterungPos);
			Zaehler := KernErweiterungPos;
			while (Zaehler < Kern.Count) and (Gross(Copy(Kern.Strings[Zaehler], 1, 28)) <> '////KERN-ERWEITERUNG-AUSGABE') do Inc(Zaehler);
			KernErweiterungAusgabePos := Zaehler;
			if KernErweiterungAusgabePos < Kern.Count then
			begin
				Kern.Delete(KernErweiterungPos);
				for Zaehler := KernErweiterungPos to KernErweiterungAusgabePos - 3 do
				begin
					KernErweiterung.Add(Copy(Kern.Strings[KernErweiterungPos], 5, Length(Kern.Strings[KernErweiterungPos])));
					Kern.Delete(KernErweiterungPos);
				end;
				KernErweiterung.SaveToFile(Kernprogramm_Erweiterung_Editorfile_Init);
				Kern.Delete(KernErweiterungPos);
				Kern.Delete(KernErweiterungPos);
				KernErweiterung.Clear;
				for Zaehler := KernErweiterungPos to Kern.Count - 1 do
				begin
					KernErweiterung.Add(Copy(Kern.Strings[KernErweiterungPos], 3, Length(Kern.Strings[KernErweiterungPos])));
					Kern.Delete(KernErweiterungPos);
				end;
				KernErweiterung.SaveToFile(Kernprogramm_Erweiterung_Editorfile_Ausgabe);
			end
			else
			begin
				for Zaehler := KernErweiterungPos to Kern.Count - 1 do
				begin
					KernErweiterung.Add(Copy(Kern.Strings[KernErweiterungPos], 3, Length(Kern.Strings[KernErweiterungPos])));
					Kern.Delete(KernErweiterungPos);
				end;
				KernErweiterung.SaveToFile(Kernprogramm_Erweiterung_Editorfile_Ausgabe);
			end;
			KernErweiterung.Free;
		end;
		Kern.SaveToFile(Kernprogramm_Editorfile);
		Kern.Free;
	end;
	datei_abtrennen(datei, editor_wrkfile);
	datei_abtrennen(datei, var_datfile);
	if not Projekt_Neuer_Als(4.9, 2) then
	begin
		autofunktionen := '{P   1}{Editor-Einstellungen=I1K1S1A1F1}';
		assignfile(Source, editor_wrkfile);{&CK27:Prozedur erweitert / Anfang}
		{$I-} reset(Source);{$I+}
		if ioresult = 0 then
		begin
			repeat
				readln(Source, aut);
				if pos('Editor-Einstellungen', aut) > 0 then autofunktionen := aut;
			until (COPY(aut, 3,4) > '   1') or EOF(Source);
			closefile(Source);
		end;{&CK27:Ende}
		create_wrk(NIL, autofunktionen);
	end;
end;

procedure speichere_daten_range(var datei: file);
begin
	datei_anhaengen(datei, range_datfile);
	datei_anhaengen(datei, range_wrkfile);
end;

procedure lade_daten_range(var datei: file);
begin
  datei_abtrennen(datei, range_datfile);
  datei_abtrennen(datei, range_wrkfile);
end;

procedure speichere_daten_graph(var datei: file);
begin
  datei_anhaengen(datei, graphdat_file);
end;

procedure lade_daten_graph(var datei: file; anhaengen: Boolean);
var
  graph_datei: file;
  quelldatei: file;
  pz, quelldatei_groesse: Longint;
  byterec: array[1..1000] of Byte;
begin
  if not anhaengen then datei_abtrennen(datei, graphdat_file)
	else
	begin
    datei_abtrennen(datei, td + '\graf.tmp');
    if fileexists(td + '\graf.tmp') then
    begin
      assignfile(graph_datei, graphdat_file);
			reset(graph_datei, 1);
      seek(graph_datei, filesize(graph_datei));
      quelldatei_groesse := dateigroesse(td + '\graf.tmp');
      if quelldatei_groesse <> 0 then
			begin
        assignfile(quelldatei, td + '\graf.tmp');
        reset(quelldatei, 1);
        for pz := 1 to quelldatei_groesse div 1000 do
        begin
					blockread(quelldatei, byterec[1], 1000);
          blockwrite(graph_datei, byterec[1], 1000);
        end;
        blockread(quelldatei, byterec[1], quelldatei_groesse mod 1000);
        blockwrite(graph_datei, byterec[1], quelldatei_groesse mod 1000);
        closefile(quelldatei);
			end;
      closefile(graph_datei);

      datei_loeschen(td + '\graf.tmp');{&SB117: geändert}
    end;
  end;
end;

procedure speichere_daten_messdaten(var datei: file);
begin
  datei_anhaengen(datei, mesfile);
end;

procedure lade_daten_messdaten(var datei: file);
var
  alte_messdatei: file;
begin
	datei_loeschen(mesfile);{&SB117: geändert}

	datei_abtrennen(datei, mesfile);
end;

procedure speichere_daten_serielle_messdaten(var datei: file);
var Serielle_Daten: RSerielle_Daten;
		pz, pz2: Integer;
begin
	with Serielle_Daten do
	begin
		Build := Pakma_Build;
		Unterdaten_Anzahl := 0;
		for pz := 1 to 4 do for pz2 := 1 to 8 do
		begin
			if pakmessx.serielle_werte[pz].daten[pz2].anzahl <> 0 then Inc(Unterdaten_Anzahl);
			serielle_werte[pz][pz2] := pakmessx.serielle_werte[pz].daten[pz2].anzahl;
		end;
	end;
	Speichere_Block(Datei, @Serielle_Daten, SizeOf(RSerielle_Daten));
	for pz := 1 to 4 do for pz2 := 1 to 8 do if serielle_werte[pz].daten[pz2].anzahl <> 0 then
	begin
		speichere_block(datei, @serielle_werte[pz].daten[pz2].werte[0], serielle_werte[pz].daten[pz2].anzahl * sizeof(Real48));
	end;
end;

procedure lade_daten_serielle_messdaten(var datei: file);
var Serielle_Daten: RSerielle_Daten;
		pz, pz2, pz3: Integer;
		Zeiger: Pointer;
begin
	Serielle_Daten := PSerielle_Daten(Lade_Block(Datei))^;
	for pz := 1 to 4 do for pz2 := 1 to 8 do
	begin
		if Serielle_Daten.serielle_werte[pz][pz2] <> 0 then
		begin
			zeiger := lade_block(datei);
			dec(Serielle_Daten.unterdaten_anzahl);
			new(serielle_werte[pz].daten[pz2].werte);
			serielle_werte[pz].daten[pz2].anzahl := Serielle_Daten.serielle_werte[pz][pz2];
			for pz3 := 0 to serielle_werte[pz].daten[pz2].anzahl - 1 do serielle_werte[pz].daten[pz2].werte[pz3] := pwertarray(zeiger)[pz3];
		end
		else serielle_werte[pz].daten[pz2].anzahl := 0
	end;
	for pz := 1 to Serielle_Daten.unterdaten_anzahl do lade_block(datei);
	{Unterdaten laden: nur wegen Aufwärtskompatibilität}
end;

procedure speichere_daten_serielle_mausmessdaten(var datei: file);
var SerielleMaus_Daten: RSerielleMaus_Daten;
		pz, pz2: Integer;
begin
	with SerielleMaus_Daten do
	begin
		Build := Pakma_Build;
		Unterdaten_Anzahl := 0;
		for pz := 1 to 4 do for pz2 := 1 to 8 do
		begin
			if pakmessx.serielleMaus_werte[pz].daten[pz2].anzahl <> 0 then Inc(Unterdaten_Anzahl);
			serielleMaus_werte[pz][pz2] := pakmessx.serielleMaus_werte[pz].daten[pz2].anzahl;
		end;
	end;
	Speichere_Block(Datei, @SerielleMaus_Daten, SizeOf(RSerielleMaus_Daten));
	for pz := 1 to 4 do for pz2 := 1 to 8 do if serielleMaus_werte[pz].daten[pz2].anzahl <> 0 then
	begin
		speichere_block(datei, @serielleMaus_werte[pz].daten[pz2].werte[0], serielleMaus_werte[pz].daten[pz2].anzahl * sizeof(TPoint));
	end;
end;

procedure lade_daten_serielle_Mausmessdaten(var datei: file);
var SerielleMaus_Daten: RSerielleMaus_Daten;
		pz, pz2, pz3: Integer;
		Zeiger: Pointer;
begin
	SerielleMaus_Daten := PSerielleMaus_Daten(Lade_Block(Datei))^;
	for pz := 1 to 4 do for pz2 := 1 to 8 do
	begin
		if SerielleMaus_Daten.serielleMaus_werte[pz][pz2] <> 0 then
		begin
			zeiger := lade_block(datei);
			dec(SerielleMaus_Daten.unterdaten_anzahl);
			new(serielleMaus_werte[pz].daten[pz2].werte);
			serielleMaus_werte[pz].daten[pz2].anzahl := SerielleMaus_Daten.serielleMaus_werte[pz][pz2];
			for pz3 := 0 to serielleMaus_werte[pz].daten[pz2].anzahl - 1 do serielleMaus_werte[pz].daten[pz2].werte[pz3] := ppointarray(zeiger)[pz3];
		end
		else serielleMaus_werte[pz].daten[pz2].anzahl := 0
	end;
	for pz := 1 to SerielleMaus_Daten.unterdaten_anzahl do lade_block(datei);
	{Unterdaten laden: nur wegen Aufwärtskompatibilität}
end;

procedure speichere_daten_ausgabefenster(var datei: file; fenster: tgedit);
var
	elementzaehler, pz: Integer;
	temp_pos: Longint;
	ausgabefenster_daten: rausgabefenster_daten;
begin
  with ausgabefenster_daten do
  begin
		unterdaten_anzahl := Fenster.EbenenGruppen.Count + Fenster.Ebenen.Count;{hier Anzahl der Unterdaten definieren, falls Daten für Ausgabefenster > max_record_size}
    titel := fenster.titel;
    x := fenster.left;
    y := fenster.top;
    breite := fenster.Width;
		hoehe := fenster.Height;
    case fenster.windowstate of
			wsnormal: fenster_status := sw_restore;
      wsminimized: fenster_status := sw_showminimized;
			wsmaximized: fenster_status := sw_showmaximized;
    end;
		linienfarbe := fenster.linienfarbe;
    fuellfarbe := fenster.fuellfarbe;

(*bezug_graph:=fenster^.bezug_graph;
		bezug_index:=fenster^.bezug_index;
		bezug_punkt:=fenster^.bezug_punkt;
		var_of_interest:=fenster^.var_of_interest;
		maxvar:=fenster^.maxvar;
		varname:=fenster^.varname;
		varbez:=fenster^.varbez;*)

    stempel_ein := fenster.stempel_ein;
		stempelschritt := fenster.stempelschritt;

    elementzaehler := 0;
    for pz := 0 to fenster.liste^.Count - 1 do if (pelement(fenster.liste^.items^[pz])^.typ >= ed_zlinie) and (pelement(fenster.liste^.items^[pz])^.typ <> ed_ausgabe) then inc(elementzaehler);
    element_anzahl := elementzaehler;

		bild_id := fenster.bild_id;
    bild_datei := fenster.bild_datei;
    bild_datum := fenster.bild_datum;

		if not fileexists(td + '\bild' + stri(fenster.ausgabe_nr) + '.tmp') then fenster.bild_status := id_bild_keines;
    bild_status := fenster.bild_status;

    bild_typ := fenster.bild_typ;
		bild_x := fenster.bild_x;
		bild_y := fenster.bild_y;

		bezug_graphx := fenster.bezug_graphx;
		bezug_graphy := fenster.bezug_graphy;
		bezug_index := fenster.bezug_index;
		bezug_punkt := fenster.bezug_punkt;

		EbenenGruppenAnzahl := Fenster.EbenenGruppen.Count;
		GewaehlteEbenenGruppe := Fenster.GewaehlteEbenenGruppe;

		EbenenAnzahl := Fenster.Ebenen.Count;
		AktiveEbene := Fenster.AktiveEbene;
		if not PEbene(Fenster.Ebenen.At(Fenster.AktiveEbene)).Daten.Sichtbar then
		begin
			pz := 0;
			while pz < Fenster.Ebenen.Count do
			begin
				if PEbene(Fenster.Ebenen.At(pz)).Daten.Sichtbar then
				begin
					AktiveEbene := pz;
					break;
				end;
				Inc(pz);
			end;
		end;
	end;
	speichere_block(datei, @ausgabefenster_daten, sizeof(rausgabefenster_daten));

	for pz := 0 to Fenster.EbenenGruppen.Count - 1 do speichere_block(datei, @PEbenenGruppe(Fenster.EbenenGruppen.Items[pz]).Daten, SizeOf(REbenenGruppe));
	for pz := 0 to Fenster.Ebenen.Count - 1 do speichere_block(datei, @PEbene(Fenster.Ebenen.Items[pz]).Daten, SizeOf(REbene));
	{Hier jetzt evtl. Unterdaten abspeichern}

	for pz := 0 to fenster.liste^.Count - 1 do if (pelement(fenster.liste^.items^[pz])^.typ >= ed_zlinie) and (pelement(fenster.liste^.items^[pz])^.typ <> ed_ausgabe) then
			speichere_daten_element(datei, pelement(fenster.liste^.items^[pz]));
end;

function lade_daten_ausgabefenster(var datei: file): tgedit;
var
	temp_pos: Longint;
	fenster: tgedit;
	mmessage: tmessage;
	pz: Longint;
  element: pointer;
	ausgabefenster_daten: rausgabefenster_daten;
	titel_string, VideoDatei: String;
	Exists: Boolean;

	function iszahl(Text: shortstring): Boolean;
	var
		code: Integer;
		zahl: Integer;
	begin
		val(Text, zahl, code);
		iszahl := code = 0;
  end;
begin
  {	inc(ausgaben_nr);} {&SB39d: ausgeklammert}
	{	aendern_gr:=false;}
  ausgabefenster_daten := pausgabefenster_daten(lade_block(datei))^;

	if (copy(ausgabefenster_daten.titel, 1,9) = 'Ausgaben ') and {&SB47: geändert}
		iszahl(copy(ausgabefenster_daten.titel, 10,length(ausgabefenster_daten.titel) - 9)) then titel_string := 'Ausgaben ' + stri(pakmaform.ausgaben.Count + 1)
	else titel_string := ausgabefenster_daten.titel;

	fenster := tgedit.Create(application);
	lade_daten_ausgabefenster := fenster;
	with fenster do
	begin
		titel := titel_string;

		setbounds(ausgabefenster_daten.x, ausgabefenster_daten.y, ausgabefenster_daten.breite, ausgabefenster_daten.hoehe);
		fenster_status := ausgabefenster_daten.fenster_status;
		linienfarbe := ausgabefenster_daten.linienfarbe;
		fuellfarbe := ausgabefenster_daten.fuellfarbe;

(*bezug_graph:=ausgabefenster_daten.bezug_graph;
		bezug_index:=ausgabefenster_daten.bezug_index;
		bezug_punkt:=ausgabefenster_daten.bezug_punkt;
		var_of_interest:=ausgabefenster_daten.var_of_interest;
		maxvar:=ausgabefenster_daten.maxvar;
		varname:=ausgabefenster_daten.varname;
		varbez:=ausgabefenster_daten.varbez;*)

		stempel_ein := ausgabefenster_daten.stempel_ein;
		stempelschritt := ausgabefenster_daten.stempelschritt;

		bild_id := ausgabefenster_daten.bild_id;
		bild_datei := ausgabefenster_daten.bild_datei;
		bild_datum := ausgabefenster_daten.bild_datum;
		bild_status := ausgabefenster_daten.bild_status;
		bild_typ := ausgabefenster_daten.bild_typ;
		bild_x := ausgabefenster_daten.bild_x;
		bild_y := ausgabefenster_daten.bild_y;

		if not projekt_neuer_als(4.1,0) then
		begin
			bezug_graphx := -1;
			bezug_graphy := -1;
			bezug_index := -1;
			bezug_punkt := startp;
		end
		else
		begin
			bezug_graphx := ausgabefenster_daten.bezug_graphx;
			bezug_graphy := ausgabefenster_daten.bezug_graphy;
			bezug_index := ausgabefenster_daten.bezug_index;
			bezug_punkt := ausgabefenster_daten.bezug_punkt;
		end;

		ResetEbenen;
		if Projekt_Neuer_Als(4.7, 0) then
		begin
			EbenenGruppen.FreeAll;
			if Projekt_Neuer_Als(4.9, 1) then
			begin
				for pz := 1 to Ausgabefenster_Daten.EbenenGruppenAnzahl do EbenenGruppen.Insert(new(PEbenenGruppe, Init(REbenenGruppe(Lade_Block(Datei)^))));
				GewaehlteEbenenGruppe := Ausgabefenster_Daten.GewaehlteEbenenGruppe;
			end
			else
			begin
				for pz := 1 to Ausgabefenster_Daten.EbenenGruppenAnzahl do EbenenGruppen.AtInsert(0, new(PEbenenGruppe, Init(REbenenGruppe(Lade_Block(Datei)^))));
				GewaehlteEbenenGruppe := Ausgabefenster_Daten.EbenenGruppenAnzahl - 1 - Ausgabefenster_Daten.GewaehlteEbenenGruppe;
			end;
			Ausgabefenster_Daten.Unterdaten_Anzahl := Ausgabefenster_Daten.Unterdaten_Anzahl - Ausgabefenster_Daten.EbenengruppenAnzahl;
			Ebenen.FreeAll;
			for pz := 1 to Ausgabefenster_Daten.EbenenAnzahl do Ebenen.Insert(new(PEbene, Init(REbene(Lade_Block(Datei)^))));
			AktiveEbene := Ausgabefenster_Daten.AktiveEbene;
			if not PEbene(Ebenen.At(AktiveEbene)).Daten.Sichtbar then
			begin
				pz := 0;
				while pz < Ebenen.Count do
				begin
					if PEbene(Ebenen.At(pz)).Daten.Sichtbar then
					begin
						AktiveEbene := pz;
						break;
					end;
					Inc(pz);
				end;
			end;
			Ausgabefenster_Daten.Unterdaten_Anzahl := Ausgabefenster_Daten.Unterdaten_Anzahl - Ausgabefenster_Daten.EbenenAnzahl;
		end;

		for pz := 1 to ausgabefenster_daten.unterdaten_anzahl do lade_block(datei);
		{Unterdaten laden: nur wegen Aufwärtskompatibilität}

		for pz := 1 to ausgabefenster_daten.element_anzahl do
		begin
			element := lade_daten_element(datei, fenster);
			if element <> NIL then liste^.insert(element);
		end;
		for pz := 0 to liste.Count - 1 do
		begin
			pelement(liste.items[pz]).verschiebe_rel_nullpunkt;
			pelement(liste.items[pz]).verschiebe_abs_versatz;
			pelement(liste.items[pz]).Skalierung_festlegen;
		end;
		for pz := 0 to liste.Count - 1 do if PElement(liste.items[pz]).Typ = ed_Skala then PSkala(liste.items[pz]).BerechneSkala;
		SetzeTitel;
	end;
(*	with mmessage do
	begin
		case ausgabefenster_daten.fenster_status of
			sw_showmaximized: wparam:=size_maximized;
			sw_showminimized: wparam:=size_minimized;
			sw_restore: wparam:=size_restored;
		end;
		lparam:=ausgabefenster_daten.breite+65536*ausgabefenster_daten.hoehe;
	end;*)
	if (ausgabefenster_daten.fenster_status = sw_restore) or (ausgabefenster_daten.fenster_status = sw_showminimized) then
	{&SB63c: geändert}
	begin
		showwindow(fenster.handle, ausgabefenster_daten.fenster_status);
		setwindowpos(fenster.handle, fenster.handle,
			ausgabefenster_daten.x, ausgabefenster_daten.y, ausgabefenster_daten.breite, ausgabefenster_daten.hoehe, swp_nosize);
	end;
end;

procedure speichere_daten_element(var datei: file; teil: pointer);
var
	element_typ: Byte;
	minval, maxval, intervall: Real48;
	n: Word;
	b: shortstring;
	Element_Erweiterungen: PElement_Erweiterungen;

  function get_element_typ(element: pelement): Byte;
  begin
    case element^.typ of
			ed_zLinie: get_element_typ := id_ed_zlinie;
      ed_zRechteck: get_element_typ := id_ed_zrechteck;
			ED_Vektor: get_element_typ := id_ed_vektor;
			ed_feder: get_element_typ := id_ed_feder;
			ed_Widerstandkette: get_element_typ := id_ed_widerstandkette;
			ed_bitmap: get_element_typ := id_ed_bitmap;
			ed_kreis: get_element_typ := id_ed_kreis;
			ed_Pfeil: get_element_typ := id_ed_pfeil;
			ed_PfeilNeu: get_element_typ := id_ed_pfeilNeu;
			ed_uhr: get_element_typ := id_ed_uhr;
			ed_text: get_element_typ := id_ed_text;
			ed_skala: get_element_typ := id_ed_skala;
			ed_vektor_Reihe: get_element_typ := id_ed_vektor_reihe;
			ed_grossanzeige: get_element_typ := id_ed_grossanzeige;
			ed_schieber: get_element_typ := id_ed_schieber;
			ed_graph: get_element_typ := id_ed_graph;
			ed_zeigerinstrument: get_element_typ := id_ed_zeigerinstrument;
			ed_balken: get_element_typ := id_ed_balken;
			ed_benutzer_bitmap: get_element_typ := id_ed_benutzer_bitmap;

			ed_dreieck: get_element_typ := id_ed_dreieck;{&SB99: neu}
			ed_video: get_element_typ := id_ed_video;
		end;
	end;

	procedure Speichere_Element_Erweiterungen(Element: PElement);
	begin
		Element_Erweiterungen := new(PElement_Erweiterungen);
		with Element_Erweiterungen^ do
		begin
			Ebene := Element.Ebene;
			s_PhiNull := Element.s_s.PhiNull;
			e_PhiNull := Element.e_s.PhiNull;
			Startpos_long := Element.Startpos;
			Endpos_long := Element.Endpos;
		end;
		Speichere_Block(Datei, Element_Erweiterungen, SizeOf(RElement_Erweiterungen));
		Dispose(Element_Erweiterungen);
  end;

  procedure speichere_daten_pelement(element: pelement);
  var
    element_daten: preines_element_daten;
    pz: Word;
	begin
    element_daten := new(preines_element_daten);
    with element_daten^ do
    begin
      startpos.x := element^.startpos.x;
      startpos.y := element^.startpos.y;
      endpos.x := element^.endpos.x;
      endpos.y := element^.endpos.y;
      s_s := element^.s_s^.st;
      e_s := element^.e_s^.st;
      stempeln := element^.stempeln;
      polar := element^.polar;
			l_farbe := element^.l_farbe;
      f_farbe := element^.f_farbe;
      l_breite := element^.l_breite;
      radius := element^.radius;
			typ := element_typ;
      unterelemente_anzahl := 1;

      liniendicke := element^.liniendicke;{&SB102: neu}
      linienmuster := element^.linienmuster;

      Name := element^.Name;

      if (s_s.typ = absolut) and (s_s.xskaltyp = bereich) and not ((s_s.xbez = konst) and not s_s.null_noch_setzen) then s_s.f_x := s_s.f_x * 465 / 600;
      if (e_s.typ = absolut) and (e_s.xskaltyp = bereich) and not ((e_s.xbez = konst) and not e_s.null_noch_setzen) then e_s.f_x := e_s.f_x * 465 / 600;
      in_hintergrund_zeichnen := element.in_hintergrund_zeichnen;
    end;
    speichere_block(datei, element_daten, sizeof(rreines_element_daten));
    dispose(element_daten);
		Speichere_Element_Erweiterungen(Element);
	end;

	procedure speichere_daten_vektor(element: pvektor);
	var
		element_daten: pvektor_daten;
		pz: Word;
  begin
    element_daten := new(pvektor_daten);
    with element_daten^ do
    begin
      startpos.x := element^.startpos.x;
			startpos.y := element^.startpos.y;
      endpos.x := element^.endpos.x;
			endpos.y := element^.endpos.y;
      s_s := element^.s_s^.st;
			e_s := element^.e_s^.st;
      stempeln := element^.stempeln;
      polar := element^.polar;
      l_farbe := element^.l_farbe;
      f_farbe := element^.f_farbe;
      l_breite := element^.l_breite;
			radius := element^.radius;
      typ := element_typ;
      unterelemente_anzahl := 1;

      darstellung := element^.darstellung;

      liniendicke := element^.liniendicke;{&SB102: neu}
      linienmuster := element^.linienmuster;

      Name := element^.Name;
      in_hintergrund_zeichnen := element.in_hintergrund_zeichnen;

      //wegen Abwärtskompatibilität
      neu_e_s := element^.e_s^.st;
      e_s.f_xb := e_s.f_x;
      e_s.f_yb := e_s.f_y;
			if (e_s.typ = absolut){and (e_s.xskaltyp=bereich) and (e_s.yskaltyp=bereich)} then
      begin
        e_s.ref_index := -1;
        e_s.ref_dx := 0;
				e_s.ref_dy := 0;

				if not ((e_s.xbez = konst) and not e_s.null_noch_setzen) then
        begin
          loaddata(e_s.xskal, n, b, minval, maxval);
          intervall := abs(maxval - minval);
          e_s.f_xb := e_s.f_xb * (bildprozx * 465) / intervall;
          e_s.xskaltyp := nicht;
        end
        else
        begin
          e_s.xbez := konstant;
					e_s.xskal := konstant;
          e_s.f_xb := e_s.f_x;
          e_s.xskaltyp := nicht;
        end;
        if not ((e_s.ybez = konst) and not e_s.null_noch_setzen) then
        begin
          loaddata(e_s.yskal, n, b, minval, maxval);
          intervall := abs(maxval - minval);
          e_s.f_yb := e_s.f_yb * (bildprozy * 465) / intervall;
          e_s.yskaltyp := nicht;
        end
        else
        begin
          e_s.ybez := konstant;
          e_s.yskal := konstant;
          e_s.f_yb := e_s.f_y;
					e_s.yskaltyp := nicht;
        end;
				e_s.null_noch_setzen := True;
      end;
      e_s.null.x := 0;
      e_s.null.y := 0;
      if e_s.xbez = konst then e_s.xbez := konstant;
			if e_s.ybez = konst then e_s.ybez := konstant;

			if (s_s.typ = absolut) and (s_s.xskaltyp = bereich) and not ((s_s.xbez = konst) and not s_s.null_noch_setzen) then s_s.f_x := s_s.f_x * 465 / 600;
			if (neu_e_s.typ = absolut) and (neu_e_s.xskaltyp = bereich) and not ((neu_e_s.xbez = konst) and not neu_e_s.null_noch_setzen) then neu_e_s.f_x := neu_e_s.f_x * 465 / 600;
		end;
		speichere_block(datei, element_daten, sizeof(rvektor_daten));
		dispose(element_daten);
		Speichere_Element_Erweiterungen(Element);
	end;

	procedure speichere_daten_feder(element: pfeder);
  var
    element_daten: pfeder_daten;
    pz: Word;
  begin
		element_daten := new(pfeder_daten);
    with element_daten^ do
		begin
      startpos.x := element^.startpos.x;
      startpos.y := element^.startpos.y;
      endpos.x := element^.endpos.x;
			endpos.y := element^.endpos.y;
      s_s := element^.s_s^.st;
			e_s := element^.e_s^.st;
      stempeln := element^.stempeln;
			polar := element^.polar;
      l_farbe := element^.l_farbe;
			f_farbe := element^.f_farbe;
			l_breite := element^.l_breite;
			radius := element^.radius;
			typ := element_typ;
			unterelemente_anzahl := 1;

			breite := element^.breite;
			strichanzahl := element^.strichanzahl;

			liniendicke := element^.liniendicke;{&SB102: neu}
			linienmuster := element^.linienmuster;

			Name := element^.Name;

			if (s_s.typ = absolut) and (s_s.xskaltyp = bereich) and not ((s_s.xbez = konst) and not s_s.null_noch_setzen) then s_s.f_x := s_s.f_x * 465 / 600;
			if (e_s.typ = absolut) and (e_s.xskaltyp = bereich) and not ((e_s.xbez = konst) and not e_s.null_noch_setzen) then e_s.f_x := e_s.f_x * 465 / 600;
			in_hintergrund_zeichnen := element.in_hintergrund_zeichnen;
		end;
		speichere_block(datei, element_daten, sizeof(rfeder_daten));
		dispose(element_daten);
		Speichere_Element_Erweiterungen(Element);
	end;

	procedure speichere_daten_widerstandkette(element: pwiderstandkette);
	var
		element_daten: pwiderstandkette_daten;
		pz: Word;
	begin
		element_daten := new(pwiderstandkette_daten);
		with element_daten^ do
		begin
			startpos.x := element^.startpos.x;
			startpos.y := element^.startpos.y;
			endpos.x := element^.endpos.x;
			endpos.y := element^.endpos.y;
      s_s := element^.s_s^.st;
			e_s := element^.e_s^.st;
      stempeln := element^.stempeln;
      polar := element^.polar;
      l_farbe := element^.l_farbe;
      f_farbe := element^.f_farbe;
      l_breite := element^.l_breite;
      radius := element^.radius;
			typ := element_typ;
      unterelemente_anzahl := 1;

      W_breite := element^.w_breite;
      W_laenge := element^.w_laenge;
      W_anzahl := element^.w_anzahl;
      W_auto := element^.w_auto;
			l_auto := element^.l_auto;
      w_laenge_auto := element^.w_laenge_auto;
			W_pos := element^.w_pos;
      f_l := element^.f_l;

      Name := element^.Name;

      if (s_s.typ = absolut) and (s_s.xskaltyp = bereich) and not ((s_s.xbez = konst) and not s_s.null_noch_setzen) then s_s.f_x := s_s.f_x * 465 / 600;
			if (e_s.typ = absolut) and (e_s.xskaltyp = bereich) and not ((e_s.xbez = konst) and not e_s.null_noch_setzen) then e_s.f_x := e_s.f_x * 465 / 600;
			in_hintergrund_zeichnen := element.in_hintergrund_zeichnen;

      w_anzahlbez := element.w_anzahlbez;
    end;
    speichere_block(datei, element_daten, sizeof(rwiderstandkette_daten));
    dispose(element_daten);
		Speichere_Element_Erweiterungen(Element);
	end;

	procedure speichere_daten_text(element: ptext);
	var
		element_daten: ptext_daten;
		pz: Word;
	begin
		element_daten := new(ptext_daten);
		with element_daten^ do
		begin
			startpos.x := element^.startpos.x;
			startpos.y := element^.startpos.y;
			endpos.x := element^.endpos.x;
			endpos.y := element^.endpos.y;
			s_s := element^.s_s^.st;
			e_s := element^.e_s^.st;
			stempeln := element^.stempeln;
			polar := element^.polar;
			l_farbe := element^.l_farbe;
			f_farbe := element^.f_farbe;
			l_breite := element^.l_breite;
			radius := element^.radius;
			typ := element_typ;
			unterelemente_anzahl := 1;

			strcopy(zeile, element^.zeile);
			strcopy(schriftart, element^.schriftart);
			strcopy(schriftgroesse, element^.schriftgroesse);
			schriftgroessewert := element^.schriftgroessewert;
			schrift_fett := element^.schrift_fett;

			Name := element^.Name;

			if (s_s.typ = absolut) and (s_s.xskaltyp = bereich) and not ((s_s.xbez = konst) and not s_s.null_noch_setzen) then s_s.f_x := s_s.f_x * 465 / 600;
			if (e_s.typ = absolut) and (e_s.xskaltyp = bereich) and not ((e_s.xbez = konst) and not e_s.null_noch_setzen) then e_s.f_x := e_s.f_x * 465 / 600;
			in_hintergrund_zeichnen := element.in_hintergrund_zeichnen;
		end;
		speichere_block(datei, element_daten, sizeof(rtext_daten));
		dispose(element_daten);
		Speichere_Element_Erweiterungen(Element);
	end;

	procedure speichere_daten_skala(element: pskala);
	var
		element_daten: pskala_daten;
		pz: Word;
	begin
		element_daten := new(pskala_daten);
		with element_daten^ do
		begin
			startpos.x := element^.startpos.x;
			startpos.y := element^.startpos.y;
			endpos.x := element^.endpos.x;
			endpos.y := element^.endpos.y;
			s_s := element^.s_s^.st;
			e_s := element^.e_s^.st;
			stempeln := element^.stempeln;
			polar := element^.polar;
			l_farbe := element^.l_farbe;
			f_farbe := element^.f_farbe;
			l_breite := element^.l_breite;
			radius := element^.radius;
			typ := element_typ;
			unterelemente_anzahl := 1;
			liniendicke := element^.liniendicke;{&SB102: neu}
			linienmuster := element^.linienmuster;
			Name := element^.Name;

			ReferenzName := Element.ReferenzName;
			ReferenzPunkt := Element.ReferenzPunkt;
			RichtungX := Element.RichtungX;
			StrichAbstand := Element.StrichAbstand;
			EinheitPositionObenLinks := Element.EinheitPositionObenLinks;
			NullZeichnen := Element.NullZeichnen;
			UnterteilungMehrZeichnen := Element.UnterteilungMehrZeichnen;

			if (s_s.typ = absolut) and (s_s.xskaltyp = bereich) and not ((s_s.xbez = konst) and not s_s.null_noch_setzen) then s_s.f_x := s_s.f_x * 465 / 600;
			if (e_s.typ = absolut) and (e_s.xskaltyp = bereich) and not ((e_s.xbez = konst) and not e_s.null_noch_setzen) then e_s.f_x := e_s.f_x * 465 / 600;
			in_hintergrund_zeichnen := element.in_hintergrund_zeichnen;
		end;
		speichere_block(datei, element_daten, sizeof(rskala_daten));
		dispose(element_daten);
		Speichere_Element_Erweiterungen(Element);
	end;

	procedure speichere_daten_bitmap(element: pbitmapx);
	var
		element_daten: pbitmap_daten;
		pz: Word;
	begin
		element_daten := new(pbitmap_daten);
		with element_daten^ do
    begin
      startpos.x := element^.startpos.x;
      startpos.y := element^.startpos.y;
      endpos.x := element^.endpos.x;
			endpos.y := element^.endpos.y;
      s_s := element^.s_s^.st;
			e_s := element^.e_s^.st;
      stempeln := element^.stempeln;
      polar := element^.polar;
      l_farbe := element^.l_farbe;
      f_farbe := element^.f_farbe;
      l_breite := element^.l_breite;
      radius := element^.radius;
      typ := element_typ;
			unterelemente_anzahl := 1;

      bildnr := element^.bildnr;
      horizontal_gespiegelt := element^.horizontal_gespiegelt;
      vertikal_gespiegelt := element^.vertikal_gespiegelt;

			Name := element^.Name;

      if (s_s.typ = absolut) and (s_s.xskaltyp = bereich) and not ((s_s.xbez = konst) and not s_s.null_noch_setzen) then s_s.f_x := s_s.f_x * 465 / 600;
      if (e_s.typ = absolut) and (e_s.xskaltyp = bereich) and not ((e_s.xbez = konst) and not e_s.null_noch_setzen) then e_s.f_x := e_s.f_x * 465 / 600;
      in_hintergrund_zeichnen := element.in_hintergrund_zeichnen;
    end;
    speichere_block(datei, element_daten, sizeof(rbitmap_daten));
    dispose(element_daten);
		Speichere_Element_Erweiterungen(Element);
	end;

	procedure speichere_daten_pfeil(element: ppfeil);
	var
		element_daten: ppfeil_daten;
		pz: Word;
	begin
		element_daten := new(ppfeil_daten);
		with element_daten^ do
		begin
			startpos.x := element^.startpos.x;
			startpos.y := element^.startpos.y;
			endpos.x := element^.endpos.x;
			endpos.y := element^.endpos.y;
			s_s := element^.s_s^.st;
			e_s := element^.e_s^.st;
			stempeln := element^.stempeln;
			polar := element^.polar;
			l_farbe := element^.l_farbe;
			f_farbe := element^.f_farbe;
			l_breite := element^.l_breite;
			radius := element^.radius;
			typ := element_typ;
			unterelemente_anzahl := 1;

			breite := element^.breite;
			breite_f := element^.breite_f;
			Laenge := element^.laenge;
			dreh_mitte := element^.dreh_mitte;
			lauf_faktor := element^.lauf_faktor;
			alter_wert := element^.alter_wert;
			Editierbreite := element^.editierbreite;

			liniendicke := element^.liniendicke;{&SB102: neu}
			linienmuster := element^.linienmuster;

			Name := element^.Name;

			if (s_s.typ = absolut) and (s_s.xskaltyp = bereich) and not ((s_s.xbez = konst) and not s_s.null_noch_setzen) then s_s.f_x := s_s.f_x * 465 / 600;
			if (e_s.typ = absolut) and (e_s.xskaltyp = bereich) and not ((e_s.xbez = konst) and not e_s.null_noch_setzen) then e_s.f_x := e_s.f_x * 465 / 600;
			in_hintergrund_zeichnen := element.in_hintergrund_zeichnen;
		end;
		speichere_block(datei, element_daten, sizeof(rpfeil_daten));
		dispose(element_daten);
		Speichere_Element_Erweiterungen(Element);
	end;

	procedure speichere_daten_pfeilNeu(element: ppfeilNeu);
	var
		element_daten: ppfeilNeu_daten;
		pz: Word;
	begin
		element_daten := new(ppfeilNeu_daten);
		with element_daten^ do
		begin
			startpos.x := element^.startpos.x;
			startpos.y := element^.startpos.y;
			endpos.x := element^.endpos.x;
			endpos.y := element^.endpos.y;
			s_s := element^.s_s^.st;
			e_s := element^.e_s^.st;
			stempeln := element^.stempeln;
			polar := element^.polar;
			l_farbe := element^.l_farbe;
			f_farbe := element^.f_farbe;
			l_breite := element^.l_breite;
			radius := element^.radius;
			typ := element_typ;
			unterelemente_anzahl := 1;

			breite := element^.breite;
			breite_f := element^.breite_f;
			Laenge := element^.laenge;
			FesteLaenge := element^.FesteLaenge;
			dreh_mitte := element^.dreh_mitte;
			lauf_faktor := element^.lauf_faktor;
			Editierbreite := element^.editierbreite;
			liniendicke := element^.liniendicke;{&SB102: neu}
			linienmuster := element^.linienmuster;
			Name := element^.Name;
			if (s_s.typ = absolut) and (s_s.xskaltyp = bereich) and not ((s_s.xbez = konst) and not s_s.null_noch_setzen) then s_s.f_x := s_s.f_x * 465 / 600;
			if (e_s.typ = absolut) and (e_s.xskaltyp = bereich) and not ((e_s.xbez = konst) and not e_s.null_noch_setzen) then e_s.f_x := e_s.f_x * 465 / 600;
			in_hintergrund_zeichnen := element.in_hintergrund_zeichnen;
      alter_wert := element^.alter_wert;
		end;
		speichere_block(datei, element_daten, sizeof(rpfeilNeu_daten));
		dispose(element_daten);
		Speichere_Element_Erweiterungen(Element);
	end;

	procedure speichere_daten_vektor_reihe(element: pvektor_reihe);
	var
		element_daten: pvektor_reihe_daten;
		element_sub_daten: pvektor_reihe_sub_daten;
		sub_element: pelt_item;
		pz: Word;
	begin
		element_daten := new(pvektor_reihe_daten);
		with element_daten^ do
		begin
			startpos.x := element^.startpos.x;
			startpos.y := element^.startpos.y;
			endpos.x := element^.endpos.x;
      endpos.y := element^.endpos.y;
			s_s := element^.s_s^.st;
      e_s := element^.e_s^.st;
			stempeln := element^.stempeln;
			polar := element^.polar;
      l_farbe := element^.l_farbe;
			f_farbe := element^.f_farbe;
			l_breite := element^.liniendicke;
      radius := element^.radius;
      typ := element_typ;
      unterelemente_anzahl := element^.element_anzahl_neu + 1;
      if (element^.bild_datei <> '') and (element^.bild_dc <> 0) then inc(unterelemente_anzahl);

			Element_anzahl := element^.element_anzahl_neu;
			Element_Anzahlbez := element^.element_anzahlbez;
			reihe_endpos.x := element^.reihe_endpos.x;
			reihe_endpos.y := element^.reihe_endpos.y;
			es_s := element^.es_s^.st;
			vektorkette := element^.vektorkette;
			winkel_summe := element^.winkel_summe;

			L_SS_breite := element^.l_ss_breite;
			L_FF_breite := element^.l_ff_breite;
			res_Vek_breite := element^.res_vek_breite;
			L_SS_farbe := element^.l_ss_farbe;
			L_FF_farbe := element^.l_ff_farbe;
			res_vek_farbe := element^.res_vek_farbe;
			L_SS := element^.l_ss;
			L_FF := element^.l_ff;
			res_vek := element^.res_vek;
			Fuss := element^.fuss;
			Spitze := element^.spitze;

			Name := element^.Name;

			bild_datei := element^.bild_datei;
			horizontal_gespiegelt := element^.horizontal_gespiegelt;
			vertikal_gespiegelt := element^.vertikal_gespiegelt;
			xoffset := element^.xoffset;
			yoffset := element^.yoffset;

			if (s_s.typ = absolut) and (s_s.xskaltyp = bereich) and not ((s_s.xbez = konst) and not s_s.null_noch_setzen) then s_s.f_x := s_s.f_x * 465 / 600;
			if (es_s.typ = absolut) and (es_s.xskaltyp = bereich) and not ((es_s.xbez = konst) and not es_s.null_noch_setzen) then es_s.f_x := es_s.f_x * 465 / 600;
			in_hintergrund_zeichnen := element.in_hintergrund_zeichnen;
			linienmuster := element^.linienmuster;
			reihe_endpos_long := element.reihe_endpos;
		end;
		speichere_block(datei, element_daten, sizeof(rvektor_reihe_daten));

		element_sub_daten := new(pvektor_reihe_sub_daten);{Unterelemente speichern}
		for pz := 1 to element^.element_anzahl_neu do
		begin
			sub_element := element^.reihe^.at(pz - 1);
			with element_sub_daten^ do
			begin
				typ := sub_element^.typ;
				Elt_Nr := sub_element^.elt_nr;
				s_sR.pos_ := l2s(sub_element^.s_sr^.st_r.pos_);
				e_sR.pos_ := l2s(sub_element^.e_sr^.st_r.pos_);
      end;
			speichere_block(datei, element_sub_daten, sizeof(rvektor_reihe_sub_daten));
		end;
		dispose(element_sub_daten);

		if (element^.bild_datei <> '') and (element^.bild_dc <> 0) then datei_anhaengen(datei, td + '\rv' + stri(element^.bitmap_nr) + '.tmp');{Unterelemente speichern}

		dispose(element_daten);
		Speichere_Element_Erweiterungen(Element);
	end;

	procedure speichere_daten_grossanzeige(element: pgrossanzeige);
	var
		element_daten: pgrossanzeige_daten;
		pz: Word;
	begin
    element_daten := new(pgrossanzeige_daten);
    with element_daten^ do
		begin
      startpos.x := element^.startpos.x;
      startpos.y := element^.startpos.y;
      endpos.x := element^.endpos.x;
      endpos.y := element^.endpos.y;
			s_s := element^.s_s^.st;
			e_s := element^.e_s^.st;
      stempeln := element^.stempeln;
      polar := element^.polar;
      l_farbe := element^.l_farbe;
			f_farbe := element^.f_farbe;
      l_breite := element^.l_breite;
      radius := element^.radius;
      typ := element_typ;
      unterelemente_anzahl := 1;

			aus_var := element^.aus_var;
      eigen := element^.eigen;
      ZahlPos.x := element^.zahlpos.x;
      ZahlPos.y := element^.zahlpos.y;
      Stift := element^.stift;
      verhaeltnis := element^.verhaeltnis;

      Name := element^.Name;

			if (s_s.typ = absolut) and (s_s.xskaltyp = bereich) and not ((s_s.xbez = konst) and not s_s.null_noch_setzen) then s_s.f_x := s_s.f_x * 465 / 600;
			if (e_s.typ = absolut) and (e_s.xskaltyp = bereich) and not ((e_s.xbez = konst) and not e_s.null_noch_setzen) then e_s.f_x := e_s.f_x * 465 / 600;
    end;
    speichere_block(datei, element_daten, sizeof(rgrossanzeige_daten));
    dispose(element_daten);
		Speichere_Element_Erweiterungen(Element);
	end;

	procedure speichere_daten_schieber(element: pschieber);
	var
		element_daten: pschieber_daten;
		pz: Word;
  begin
    element_daten := new(pschieber_daten);
    with element_daten^ do
    begin
      startpos.x := element^.startpos.x;
			startpos.y := element^.startpos.y;
      endpos.x := element^.endpos.x;
      endpos.y := element^.endpos.y;
      s_s := element^.s_s^.st;
      e_s := element^.e_s^.st;
      stempeln := element^.stempeln;
      polar := element^.polar;
      l_farbe := element^.l_farbe;
			f_farbe := element^.f_farbe;
      l_breite := element^.l_breite;
			radius := element^.radius;
			typ := element_typ;
      unterelemente_anzahl := 1;

      sx := element^.sx;
      sy := element^.sy;
			sw := element^.sw;
			sh := element^.sh;
      eigen := element^.eigen;
      Stift := element^.stift;
			Position := element^.position;
      Textbreite := element^.textbreite;
      LDist := element^.ldist;
			RDist := element^.rdist;
			schrifthoehe := element^.schrifthoehe;

      Name := element^.Name;

      strcopy(kommentar2, element.kommentar2);
      strcopy(linkestellung, element.linkestellung);
      strcopy(rechtestellung, element.rechtestellung);
      startschieber := element^.startschieber;

      if (s_s.typ = absolut) and (s_s.xskaltyp = bereich) and not ((s_s.xbez = konst) and not s_s.null_noch_setzen) then s_s.f_x := s_s.f_x * 465 / 600;
      if (e_s.typ = absolut) and (e_s.xskaltyp = bereich) and not ((e_s.xbez = konst) and not e_s.null_noch_setzen) then e_s.f_x := e_s.f_x * 465 / 600;
    end;
    speichere_block(datei, element_daten, sizeof(rschieber_daten));
		dispose(element_daten);
		Speichere_Element_Erweiterungen(Element);
	end;

	procedure speichere_daten_graph(element: pgrafenfenster);
  var
    element_daten: pgraph_daten;
    element_sub_daten: pgraph_sub_daten;
    pz: Word;
  begin
    element_daten := new(pgraph_daten);
		with element_daten^ do
    begin
      startpos.x := element^.startpos.x;
      startpos.y := element^.startpos.y;
      endpos.x := element^.endpos.x;
			endpos.y := element^.endpos.y;
      s_s := element^.s_s^.st;
      e_s := element^.e_s^.st;
      stempeln := element^.stempeln;
			polar := element^.polar;
      l_farbe := element^.l_farbe;
      f_farbe := element^.f_farbe;
			l_breite := element^.l_breite;
      radius := element^.radius;
      typ := element_typ;
      unterelemente_anzahl := 1;
			for pz := 1 to max do if element^.eigen.graphauswahl[pz] then inc(unterelemente_anzahl);

			eigen := element^.eigen;
			maxvar := element^.maxvar;
      anzgraf := element^.anzgraf;
      standard := element^.standard;
      standard_typ := element^.standard_typ;
      standard_color := element^.standard_color;
      for pz := 1 to 3 do
			begin
        startpunkt_x[pz] := element^.startpunkt_x[pz];
        startpunkt_y[pz] := element^.startpunkt_y[pz];
				endpunkt_x[pz] := element^.endpunkt_x[pz];
        endpunkt_y[pz] := element^.endpunkt_y[pz];
        startpunkt_ok[pz] := element^.startpunkt_ok[pz];
        endpunkt_ok[pz] := element^.endpunkt_ok[pz];
			end;
      for pz := 1 to 5 do darstellung[pz] := element^.darstellung[pz];

			Name := element^.Name;

      if (s_s.typ = absolut) and (s_s.xskaltyp = bereich) and not ((s_s.xbez = konst) and not s_s.null_noch_setzen) then s_s.f_x := s_s.f_x * 465 / 600;
      if (e_s.typ = absolut) and (e_s.xskaltyp = bereich) and not ((e_s.xbez = konst) and not e_s.null_noch_setzen) then e_s.f_x := e_s.f_x * 465 / 600;
    end;
    speichere_block(datei, element_daten, sizeof(rgraph_daten));

    element_sub_daten := new(pgraph_sub_daten);{Unterelemente speichern}
    for pz := 1 to max do if element^.eigen.graphauswahl[pz] then
      begin
        with element_sub_daten^ do
				begin
					graf_data := element^.graf_data[pz];
					graf_ident := element^.graf_ident[pz];
        end;
        speichere_block(datei, element_sub_daten, sizeof(rgraph_sub_daten));
      end;
    dispose(element_sub_daten);

    dispose(element_daten);
		Speichere_Element_Erweiterungen(Element);
	end;

	procedure speichere_daten_zeigerinstrument(element: pzeiger);
	var
		element_daten: pzeigerinstrument_daten;
		pz: Word;
	begin
		element_daten := new(pzeigerinstrument_daten);
		with element_daten^ do
		begin
      startpos.x := element^.startpos.x;
      startpos.y := element^.startpos.y;
      endpos.x := element^.endpos.x;
      endpos.y := element^.endpos.y;
      s_s := element^.s_s^.st;
      e_s := element^.e_s^.st;
      stempeln := element^.stempeln;
      polar := element^.polar;
			l_farbe := element^.l_farbe;
			f_farbe := element^.f_farbe;
      l_breite := element^.l_breite;
      radius := element^.radius;
			typ := element_typ;
      unterelemente_anzahl := 1;

			aus_var := element^.aus_var;
      eigen := element^.eigen;
      xc := element^.xc;
			yc := element^.yc;
      sinus_l := element^.sinus_l;
			cosinus_l := element^.cosinus_l;

			Name := element^.Name;

			if (s_s.typ = absolut) and (s_s.xskaltyp = bereich) and not ((s_s.xbez = konst) and not s_s.null_noch_setzen) then s_s.f_x := s_s.f_x * 465 / 600;
			if (e_s.typ = absolut) and (e_s.xskaltyp = bereich) and not ((e_s.xbez = konst) and not e_s.null_noch_setzen) then e_s.f_x := e_s.f_x * 465 / 600;
		end;
		speichere_block(datei, element_daten, sizeof(rzeigerinstrument_daten));
		dispose(element_daten);
		Speichere_Element_Erweiterungen(Element);
	end;

	procedure speichere_daten_balken(element: pbalken);
  var
    element_daten: pbalken_daten;
    pz: Word;
  begin
		element_daten := new(pbalken_daten);
		with element_daten^ do
		begin
      startpos.x := element^.startpos.x;
      startpos.y := element^.startpos.y;
      endpos.x := element^.endpos.x;
      endpos.y := element^.endpos.y;
      s_s := element^.s_s^.st;
			e_s := element^.e_s^.st;
			stempeln := element^.stempeln;
      polar := element^.polar;
      l_farbe := element^.l_farbe;
      f_farbe := element^.f_farbe;
      l_breite := element^.l_breite;
      radius := element^.radius;
			typ := element_typ;
      unterelemente_anzahl := 1;

			aus_var := element^.aus_var;
			eigen := element^.eigen;
      graf_data := element^.graf_data;
      xc := element^.xc;
			yc := element^.yc;

			Name := element^.Name;
			BezeichnerObenRechts := Element^.BezeichnerObenRechts;

      if (s_s.typ = absolut) and (s_s.xskaltyp = bereich) and not ((s_s.xbez = konst) and not s_s.null_noch_setzen) then s_s.f_x := s_s.f_x * 465 / 600;
			if (e_s.typ = absolut) and (e_s.xskaltyp = bereich) and not ((e_s.xbez = konst) and not e_s.null_noch_setzen) then e_s.f_x := e_s.f_x * 465 / 600;
    end;
    speichere_block(datei, element_daten, sizeof(rbalken_daten));
    dispose(element_daten);
		Speichere_Element_Erweiterungen(Element);
	end;

	procedure speichere_daten_benutzer_bitmap(element: pbenutzer_bitmap);
	var
		element_daten: pbenutzer_bitmap_daten;
		pz: Word;
	begin
		element_daten := new(pbenutzer_bitmap_daten);
		with element_daten^ do
		begin
			startpos.x := element^.startpos.x;
      startpos.y := element^.startpos.y;
      endpos.x := element^.endpos.x;
      endpos.y := element^.endpos.y;
      s_s := element^.s_s^.st;
      e_s := element^.e_s^.st;
      stempeln := element^.stempeln;
      polar := element^.polar;
      l_farbe := element^.l_farbe;
			f_farbe := element^.f_farbe;
      l_breite := element^.l_breite;
      radius := element^.radius;
			typ := element_typ;
			unterelemente_anzahl := 2;

			bild_datei := element^.bild_datei;
			horizontal_gespiegelt := element^.horizontal_gespiegelt;
      vertikal_gespiegelt := element^.vertikal_gespiegelt;

      Name := element^.Name;

      if (s_s.typ = absolut) and (s_s.xskaltyp = bereich) and not ((s_s.xbez = konst) and not s_s.null_noch_setzen) then s_s.f_x := s_s.f_x * 465 / 600;
			if (e_s.typ = absolut) and (e_s.xskaltyp = bereich) and not ((e_s.xbez = konst) and not e_s.null_noch_setzen) then e_s.f_x := e_s.f_x * 465 / 600;
      in_hintergrund_zeichnen := element.in_hintergrund_zeichnen;
    end;
    speichere_block(datei, element_daten, sizeof(rbenutzer_bitmap_daten));

    datei_anhaengen(datei, td + '\bmp' + stri(element^.bitmap_nr) + '.tmp');{Unterelemente speichern}

    dispose(element_daten);
		Speichere_Element_Erweiterungen(Element);
	end;

	procedure speichere_daten_dreieck(element: pdreieck);{&SB99: neu}
	var
		element_daten: pdreieck_daten;
		pz: Word;
	begin
		element_daten := new(pdreieck_daten);
		with element_daten^ do
		begin
			startpos.x := element^.startpos.x;
      startpos.y := element^.startpos.y;
      endpos.x := element^.endpos.x;
      endpos.y := element^.endpos.y;
      s_s := element^.s_s^.st;
			e_s := element^.e_s^.st;
			stempeln := element^.stempeln;
			polar := element^.polar;
      l_farbe := element^.l_farbe;
			f_farbe := element^.f_farbe;
      l_breite := element^.l_breite;
      radius := element^.radius;
      typ := element_typ;
      unterelemente_anzahl := 1;

			winkel_links := element^.winkel_links;

			liniendicke := element^.liniendicke;{&SB102: neu}
      linienmuster := element^.linienmuster;

			Name := element^.Name;

			if (s_s.typ = absolut) and (s_s.xskaltyp = bereich) and not ((s_s.xbez = konst) and not s_s.null_noch_setzen) then s_s.f_x := s_s.f_x * 465 / 600;
			if (e_s.typ = absolut) and (e_s.xskaltyp = bereich) and not ((e_s.xbez = konst) and not e_s.null_noch_setzen) then e_s.f_x := e_s.f_x * 465 / 600;
			in_hintergrund_zeichnen := element.in_hintergrund_zeichnen;
		end;
		speichere_block(datei, element_daten, sizeof(rdreieck_daten));
		dispose(element_daten);
		Speichere_Element_Erweiterungen(Element);
	end;

	procedure speichere_daten_video(element: pvideo);
	var
		element_daten: pvideo_daten;
		pz: Word;
	begin
		element_daten := new(pvideo_daten);
		with element_daten^ do
		begin
			startpos.x := element^.startpos.x;
			startpos.y := element^.startpos.y;
			endpos.x := element^.endpos.x;
			endpos.y := element^.endpos.y;
			s_s := element^.s_s^.st;
			e_s := element^.e_s^.st;
			stempeln := element^.stempeln;
			polar := element^.polar;
			l_farbe := element^.l_farbe;
			f_farbe := element^.f_farbe;
			l_breite := element^.l_breite;
			radius := element^.radius;
			typ := element_typ;
			unterelemente_anzahl := 1;

			VideoDatei := element^.VideoDatei;
			Video_Breite := element^.Video_Breite;
			Video_Hoehe := element^.Video_Hoehe;
			VideoOriginalgroesse := element^.VideoOriginalgroesse;

			Name := element^.Name;

			if (s_s.typ = absolut) and (s_s.xskaltyp = bereich) and not ((s_s.xbez = konst) and not s_s.null_noch_setzen) then s_s.f_x := s_s.f_x * 465 / 600;
			if (e_s.typ = absolut) and (e_s.xskaltyp = bereich) and not ((e_s.xbez = konst) and not e_s.null_noch_setzen) then e_s.f_x := e_s.f_x * 465 / 600;
			in_hintergrund_zeichnen := element.in_hintergrund_zeichnen;

			VideoCounter := Round(element^.VideoCounter);
			StartFrame := element^.StartFrame;
		end;
		speichere_block(datei, element_daten, sizeof(rvideo_daten));
		dispose(element_daten);
		Speichere_Element_Erweiterungen(Element);
	end;

begin
  element_typ := get_element_typ(teil);
  case element_typ of
    id_ed_zlinie, id_ed_zrechteck, id_ed_kreis, id_ed_uhr: speichere_daten_pelement(teil);
    id_ed_vektor: speichere_daten_vektor(teil);
		id_ed_feder: speichere_daten_feder(teil);
		id_ed_Widerstandkette: speichere_daten_widerstandkette(teil);
		id_ed_text: speichere_daten_text(teil);
		id_ed_skala: speichere_daten_skala(teil);
		id_ed_bitmap: speichere_daten_bitmap(teil);
		id_ed_pfeil: speichere_daten_pfeil(teil);
		id_ed_pfeilNeu: speichere_daten_pfeilNeu(teil);		
		id_ed_vektor_Reihe: speichere_daten_vektor_reihe(teil);
		id_ed_grossanzeige: speichere_daten_grossanzeige(teil);
		id_ed_schieber: speichere_daten_schieber(teil);
		id_ed_graph: speichere_daten_graph(teil);
		id_ed_zeigerinstrument: speichere_daten_zeigerinstrument(teil);
		id_ed_balken: speichere_daten_balken(teil);
		id_ed_benutzer_bitmap: speichere_daten_benutzer_bitmap(teil);
		id_ed_dreieck: speichere_daten_dreieck(teil);{&SB99: neu}
		id_ed_video: speichere_daten_video(teil);
	end;
end;

function lade_daten_element(var datei: file; fenster: tgedit): pointer;
var
	element_typ_daten: relement_typ_daten;
	geladenes_element, lade_puffer_zeiger: pointer;
	minval, maxval, intervall: Real48;
	n, UnterElemente_Anzahl: Word;
	b: shortstring;
	Element_Erweiterungen: PElement_Erweiterungen;

	procedure pointer2nil(nelement: pelement);
	begin
		with nelement^ do
		begin
			s_s^.st.zeiger_auf_x := NIL;
			s_s^.st.zeiger_auf_y := NIL;
			s_s^.st.zeiger_ref := NIL;
			e_s^.st.zeiger_auf_x := NIL;
			e_s^.st.zeiger_auf_y := NIL;
			e_s^.st.zeiger_ref := NIL;
		end;
	end;

	procedure Lade_Element_Erweiterungen(Element: PElement; var Element_UnterElemente_Anzahl: word);
	begin
		with Element^ do
		begin
			if Projekt_Neuer_Als(4.7, 1) then
			begin
				Element_Erweiterungen := PElement_Erweiterungen(Lade_Block(Datei));
				dec(Element_UnterElemente_Anzahl);
				Ebene := Element_Erweiterungen.Ebene;
				if Projekt_Neuer_Als(4.8, 8) then
				begin
					s_s.PhiNull := Element_Erweiterungen.s_PhiNull;
					e_s.PhiNull := Element_Erweiterungen.e_PhiNull;
				end
				else
				begin
					s_s.PhiNull := 0;
					e_s.PhiNull := 0;
				end;
				if Projekt_Neuer_Als(4.9, 21) then
				begin
					startpos := Element_Erweiterungen.startpos_long;
					endpos := Element_Erweiterungen.endpos_long;
				end;
			end
			else
			begin
				Ebene := 0;
				s_s.PhiNull := 0;
				e_s.PhiNull := 0;
			end;
		end;
	end;

	function lade_daten_pelement: pointer;
	var
		element_daten: preines_element_daten;
		element: pelement;
    pz: Word;
  begin
    element_daten := preines_element_daten(lade_puffer_zeiger);
    if element_typ_daten.typ = id_ed_zlinie then element := New(pzlinie, Init(s2l(element_daten^.startpos), s2l(element_daten^.startpos),
        element_daten^.l_farbe, element_daten^.f_farbe, False, fenster))
    else if element_typ_daten.typ = id_ed_zrechteck then element := New(pzrechteck, Init(s2l(element_daten^.startpos),
        s2l(element_daten^.startpos), element_daten^.l_farbe, element_daten^.f_farbe, False, fenster))
		else if element_typ_daten.typ = id_ed_kreis then element := New(pkreis, Init(s2l(element_daten^.startpos),
        s2l(element_daten^.startpos), element_daten^.l_farbe, element_daten^.f_farbe, False, fenster))
    else if element_typ_daten.typ = id_ed_uhr then element := New(puhr, Init(s2l(element_daten^.startpos),
        s2l(element_daten^.startpos), element_daten^.l_farbe, element_daten^.f_farbe, False, fenster));
		with element^ do
    begin
      startpos := s2l(element_daten^.startpos);
			endpos := s2l(element_daten^.endpos);
			s_s^.st := element_daten^.s_s;
      e_s^.st := element_daten^.e_s;
			pointer2nil(element);
      stempeln := element_daten^.stempeln;
      polar := element_daten^.polar;
      l_farbe := element_daten^.l_farbe;
      f_farbe := element_daten^.f_farbe;
      l_breite := element_daten^.l_breite;
      radius := element_daten^.radius;

      liniendicke := element_daten^.liniendicke;{&SB102: neu}
      linienmuster := element_daten^.linienmuster;
			if not projekt_neuer_als(2.51,0) then
      begin
        liniendicke := 1;{&SB119: geändert}
        linienmuster := ps_solid;
      end;

      Name := element_daten^.Name;
      if projekt_neuer_als(4.4,21) then in_hintergrund_zeichnen := element_daten.in_hintergrund_zeichnen
			else in_hintergrund_zeichnen := (s_s.st.typ = fixiert) and (e_s.st.typ = fixiert);
    end;

    UnterElemente_Anzahl := element_daten^.UnterElemente_Anzahl;
		Lade_Element_Erweiterungen(Element, UnterElemente_Anzahl);
    for pz := 1 to UnterElemente_Anzahl do Lade_Block(Datei);
		{Unterelemente laden: nur wegen Aufwärtskompatibilität}

		lade_daten_pelement := element;
	end;

	function lade_daten_vektor: pointer;
	var
		element_daten: pvektor_daten;
    element: pvektor;
		pz: Word;
  begin
		element_daten := pvektor_daten(lade_puffer_zeiger);
    element := New(PVektor, Init(s2l(element_daten^.startpos), s2l(element_daten^.startpos), element_daten^.l_farbe,
      element_daten^.f_farbe, False, fenster));
		with element^ do
    begin
      startpos := s2l(element_daten^.startpos);
      endpos := s2l(element_daten^.endpos);
      s_s^.st := element_daten^.s_s;
      pointer2nil(element);
      stempeln := element_daten^.stempeln;
      polar := element_daten^.polar;
      l_farbe := element_daten^.l_farbe;
      f_farbe := element_daten^.f_farbe;
      l_breite := element_daten^.l_breite;
      radius := element_daten^.radius;

			darstellung := element_daten^.darstellung;

      liniendicke := element_daten^.liniendicke;{&SB102: neu}
			linienmuster := element_daten^.linienmuster;
      if not projekt_neuer_als(4.1,0) then
			begin
        if darstellung = 0 then
				begin
					liniendicke := 2;
          linienmuster := ps_solid;
        end;
      end;
			if not projekt_neuer_als(2.51,0) then
      begin
        liniendicke := 2;{&SB111: geändert}
				linienmuster := ps_solid;
      end;

			if projekt_neuer_als(4.4,17) then
      begin
        e_s^.st := element_daten^.neu_e_s;
      end
      else
      begin
        e_s^.st := element_daten^.e_s;
        if (element_daten.e_s.typ = absolut) and ((element_daten.e_s.xskaltyp = nicht) or (element_daten.e_s.yskaltyp = nicht)) then
        begin
					e_s.st.null_noch_setzen := False;
          e_s.st.ref_index := fenster.liste.Count;
          e_s.st.ref_punkt := startp;
          e_s.st.ref_dx := endpos.x - startpos.x;
					e_s.st.ref_dy := endpos.y - startpos.y;
          e_s.st.zeiger_ref := @startpos;
					if (element_daten.e_s.xskaltyp = nicht) and not ((element_daten.e_s.xbez = konst) and not element_daten.e_s.null_noch_setzen) then
          begin
            e_s.st.xskal := e_s.st.xbez;
						loaddata(e_s.st.xskal, n, b, minval, maxval);
						intervall := abs(maxval - minval);
						e_s.st.f_xb := e_s.st.f_xb * intervall / (bildprozx * 600);
						e_s.st.f_x := e_s.st.f_xb;
					end;
					if (element_daten.e_s.yskaltyp = nicht) and not ((element_daten.e_s.ybez = konst) and element_daten.e_s.null_noch_setzen) then
					begin
						e_s.st.yskal := e_s.st.ybez;
						loaddata(e_s.st.yskal, n, b, minval, maxval);
						intervall := abs(maxval - minval);
						e_s.st.f_yb := e_s.st.f_yb * intervall / (bildprozy * 465);
						e_s.st.f_y := e_s.st.f_yb;
					end;
        end;
			end;

      Name := element_daten^.Name;
      if projekt_neuer_als(4.4,21) then in_hintergrund_zeichnen := element_daten.in_hintergrund_zeichnen 
			else in_hintergrund_zeichnen := False;
		end;

    UnterElemente_Anzahl := element_daten^.UnterElemente_Anzahl;
    Lade_Element_Erweiterungen(Element, UnterElemente_Anzahl);
		for pz := 1 to UnterElemente_Anzahl do Lade_Block(Datei);
    {Unterelemente laden: nur wegen Aufwärtskompatibilität}

    lade_daten_vektor := element;
	end;

	function lade_daten_feder: pointer;
	var
		element_daten: pfeder_daten;
		element: pfeder;
		pz: Word;
	begin
		element_daten := pfeder_daten(lade_puffer_zeiger);
		element := New(Pfeder, Init(s2l(element_daten^.startpos), s2l(element_daten^.startpos), element_daten^.l_farbe,
			element_daten^.f_farbe, False, fenster));
		with element^ do
		begin
			startpos := s2l(element_daten^.startpos);
			endpos := s2l(element_daten^.endpos);
			s_s^.st := element_daten^.s_s;
			e_s^.st := element_daten^.e_s;
			pointer2nil(element);
			stempeln := element_daten^.stempeln;
			polar := element_daten^.polar;
			l_farbe := element_daten^.l_farbe;
			f_farbe := element_daten^.f_farbe;
			l_breite := element_daten^.l_breite;
			radius := element_daten^.radius;

			breite := element_daten^.breite;
			strichanzahl := element_daten^.strichanzahl;

			liniendicke := element_daten^.liniendicke;{&SB102: neu}
			linienmuster := element_daten^.linienmuster;
			if not projekt_neuer_als(2.51,0) then
			begin
				liniendicke := 1;{&SB119: geändert}
				linienmuster := ps_solid;
			end;

			Name := element_daten^.Name;
			if projekt_neuer_als(4.4,21) then in_hintergrund_zeichnen := element_daten.in_hintergrund_zeichnen
			else in_hintergrund_zeichnen := (s_s.st.typ = fixiert) and (e_s.st.typ = fixiert);
		end;

		UnterElemente_Anzahl := element_daten^.UnterElemente_Anzahl;
		Lade_Element_Erweiterungen(Element, UnterElemente_Anzahl);
		for pz := 1 to UnterElemente_Anzahl do Lade_Block(Datei);
		{Unterelemente laden: nur wegen Aufwärtskompatibilität}

		lade_daten_feder := element;
	end;

	function lade_daten_widerstandkette: pointer;
	var
		element_daten: pwiderstandkette_daten;
		element: pwiderstandkette;
    pz: Word;
	begin
    element_daten := pwiderstandkette_daten(lade_puffer_zeiger);
    element := New(Pwiderstandkette, Init(s2l(element_daten^.startpos), s2l(element_daten^.startpos), element_daten^.l_farbe,
      element_daten^.f_farbe, False, fenster));
    with element^ do
    begin
			startpos := s2l(element_daten^.startpos);
			endpos := s2l(element_daten^.endpos);
      s_s^.st := element_daten^.s_s;
			e_s^.st := element_daten^.e_s;
			pointer2nil(element);
			stempeln := element_daten^.stempeln;
      polar := element_daten^.polar;
      l_farbe := element_daten^.l_farbe;
			f_farbe := element_daten^.f_farbe;
      l_breite := element_daten^.l_breite;
      radius := element_daten^.radius;

      W_breite := element_daten^.w_breite;
			W_laenge := element_daten^.w_laenge;
      W_anzahl := element_daten^.w_anzahl;
      W_auto := element_daten^.w_auto;
			l_auto := element_daten^.l_auto;
      w_laenge_auto := element_daten^.w_laenge_auto;
      W_pos := element_daten^.w_pos;
      f_l := element_daten^.f_l;

			Name := element_daten^.Name;
			if projekt_neuer_als(4.4,21) then in_hintergrund_zeichnen := element_daten.in_hintergrund_zeichnen
			else in_hintergrund_zeichnen := (s_s.st.typ = fixiert) and (e_s.st.typ = fixiert);
			if projekt_neuer_als(4.4,23) then w_anzahlbez := element_daten.w_anzahlbez
			else w_anzahlbez := stri(w_anzahl);
			w_anzahl_alt := w_anzahl;
		end;

		UnterElemente_Anzahl := element_daten^.UnterElemente_Anzahl;
		Lade_Element_Erweiterungen(Element, UnterElemente_Anzahl);
		for pz := 1 to UnterElemente_Anzahl do Lade_Block(Datei);
		{Unterelemente laden: nur wegen Aufwärtskompatibilität}

		lade_daten_widerstandkette := element;
	end;

	function lade_daten_text: pointer;
	var
		element_daten: ptext_daten;
    element: ptext;
    pz: Word;
  begin
    element_daten := ptext_daten(lade_puffer_zeiger);
		element := New(Ptext, Init(s2l(element_daten^.startpos), s2l(element_daten^.startpos), element_daten^.l_farbe,
      element_daten^.f_farbe, False, fenster));
    with element^ do
    begin
			startpos := s2l(element_daten^.startpos);
      endpos := s2l(element_daten^.endpos);
			s_s^.st := element_daten^.s_s;
      e_s^.st := element_daten^.e_s;
			pointer2nil(element);
      stempeln := element_daten^.stempeln;
			polar := element_daten^.polar;
      l_farbe := element_daten^.l_farbe;
			f_farbe := element_daten^.f_farbe;
			l_breite := element_daten^.l_breite;
      radius := element_daten^.radius;

			strcopy(zeile, element_daten^.zeile);
      strcopy(schriftart, element_daten^.schriftart);
			strcopy(schriftgroesse, element_daten^.schriftgroesse);
      schriftgroessewert := element_daten^.schriftgroessewert;
			schrift_fett := element_daten^.schrift_fett;

      Name := element_daten^.Name;
      if projekt_neuer_als(4.4,21) then in_hintergrund_zeichnen := element_daten.in_hintergrund_zeichnen 
			else in_hintergrund_zeichnen := s_s.st.typ = fixiert;
    end;

    UnterElemente_Anzahl := element_daten^.UnterElemente_Anzahl;
		Lade_Element_Erweiterungen(Element, UnterElemente_Anzahl);
		for pz := 1 to UnterElemente_Anzahl do Lade_Block(Datei);
    {Unterelemente laden: nur wegen Aufwärtskompatibilität}

		lade_daten_text := element;
	end;

	function lade_daten_skala: pointer;
	var
		element_daten: pskala_daten;
		element: pskala;
		pz: Word;
	begin
		element_daten := pskala_daten(lade_puffer_zeiger);
		element := New(Pskala, Init(s2l(element_daten^.startpos), s2l(element_daten^.startpos), element_daten^.l_farbe,
			element_daten^.f_farbe, False, fenster));
		with element^ do
		begin
			startpos := s2l(element_daten^.startpos);
			endpos := s2l(element_daten^.endpos);
			s_s^.st := element_daten^.s_s;
			e_s^.st := element_daten^.e_s;
			pointer2nil(element);
			stempeln := element_daten^.stempeln;
			polar := element_daten^.polar;
			l_farbe := element_daten^.l_farbe;
			f_farbe := element_daten^.f_farbe;
			l_breite := element_daten^.l_breite;
			radius := element_daten^.radius;
			liniendicke := element_daten^.liniendicke;{&SB102: neu}
			linienmuster := element_daten^.linienmuster;
			if not projekt_neuer_als(2.51,0) then
			begin
				liniendicke := 1;{&SB119: geändert}
				linienmuster := ps_solid;
			end;
			Name := element_daten^.Name;
			if projekt_neuer_als(4.4,21) then in_hintergrund_zeichnen := element_daten.in_hintergrund_zeichnen
			else in_hintergrund_zeichnen := (s_s.st.typ = fixiert) and (e_s.st.typ = fixiert);

			ReferenzName := Element_Daten.ReferenzName;
			ReferenzPunkt := Element_Daten.ReferenzPunkt;
			RichtungX := Element_Daten.RichtungX;
			StrichAbstand := Element_Daten.StrichAbstand;

			if Projekt_Neuer_Als(4.8, 4) then EinheitPositionObenLinks := Element_Daten.EinheitPositionObenLinks else EinheitPositionObenLinks := True;
			if Projekt_Neuer_Als(4.8, 8) then
			begin
				NullZeichnen := element_daten.NullZeichnen;
				UnterteilungMehrZeichnen := element_daten.UnterteilungMehrZeichnen;
			end
			else
			begin
				NullZeichnen := False;
				UnterteilungMehrZeichnen := False;
			end;
		end;

		UnterElemente_Anzahl := element_daten^.UnterElemente_Anzahl;
		Lade_Element_Erweiterungen(Element, UnterElemente_Anzahl);
		for pz := 1 to UnterElemente_Anzahl do Lade_Block(Datei);
		{Unterelemente laden: nur wegen Aufwärtskompatibilität}

		lade_daten_skala := element;
	end;

	function lade_daten_bitmap: pointer;
	var
		element_daten: pbitmap_daten;
		element: pbitmapx;
		pz: Word;
	begin
		element_daten := pbitmap_daten(lade_puffer_zeiger);
		element := New(Pbitmapx, Init(s2l(element_daten^.startpos), s2l(element_daten^.startpos), element_daten^.l_farbe,
			element_daten^.f_farbe, False, fenster));
		with element^ do
		begin
			startpos := s2l(element_daten^.startpos);
			endpos := s2l(element_daten^.endpos);
			s_s^.st := element_daten^.s_s;
      e_s^.st := element_daten^.e_s;
      pointer2nil(element);
      stempeln := element_daten^.stempeln;
      polar := element_daten^.polar;
			l_farbe := element_daten^.l_farbe;
      f_farbe := element_daten^.f_farbe;
      l_breite := element_daten^.l_breite;
      radius := element_daten^.radius;

			bildnr := element_daten^.bildnr;
      horizontal_gespiegelt := element_daten^.horizontal_gespiegelt;
      vertikal_gespiegelt := element_daten^.vertikal_gespiegelt;

			Name := element_daten^.Name;
      if projekt_neuer_als(4.4,21) then in_hintergrund_zeichnen := element_daten.in_hintergrund_zeichnen
      else in_hintergrund_zeichnen := s_s.st.typ = fixiert;

			maske_erstellen;
		end;

		UnterElemente_Anzahl := element_daten^.UnterElemente_Anzahl;
    Lade_Element_Erweiterungen(Element, UnterElemente_Anzahl);
		for pz := 1 to UnterElemente_Anzahl do Lade_Block(Datei);
		{Unterelemente laden: nur wegen Aufwärtskompatibilität}

		lade_daten_bitmap := element;
	end;

	function lade_daten_pfeil: pointer;
	var
		element_daten: ppfeil_daten;
		element: ppfeil;
		pz: Word;
	begin
		element_daten := ppfeil_daten(lade_puffer_zeiger);
		element := New(Ppfeil, Init(s2l(element_daten^.startpos), s2l(element_daten^.startpos), element_daten^.l_farbe,
			element_daten^.f_farbe, False, fenster));
		with element^ do
		begin
			startpos := s2l(element_daten^.startpos);
			endpos := s2l(element_daten^.endpos);
			s_s^.st := element_daten^.s_s;
			e_s^.st := element_daten^.e_s;
			pointer2nil(element);
			stempeln := element_daten^.stempeln;
			polar := element_daten^.polar;
			l_farbe := element_daten^.l_farbe;
			f_farbe := element_daten^.f_farbe;
			l_breite := element_daten^.l_breite;
			radius := element_daten^.radius;

			breite := element_daten^.breite;
			breite_f := element_daten^.breite_f;
			Laenge := element_daten^.laenge;
			dreh_mitte := element_daten^.dreh_mitte;
			lauf_faktor := element_daten^.lauf_faktor;
			alter_wert := element_daten^.alter_wert;
			Editierbreite := element_daten^.editierbreite;

			liniendicke := element_daten^.liniendicke;{&SB102: neu}
			linienmuster := element_daten^.linienmuster;
			if not projekt_neuer_als(2.51,0) then
			begin
				liniendicke := 1;{&SB119: geändert}
				linienmuster := ps_solid;
			end;

			Name := element_daten^.Name;
			if projekt_neuer_als(4.4,21) then in_hintergrund_zeichnen := element_daten.in_hintergrund_zeichnen
			else in_hintergrund_zeichnen := False;
		end;

		UnterElemente_Anzahl := element_daten^.UnterElemente_Anzahl;
		Lade_Element_Erweiterungen(Element, UnterElemente_Anzahl);
		for pz := 1 to UnterElemente_Anzahl do Lade_Block(Datei);
		{Unterelemente laden: nur wegen Aufwärtskompatibilität}

		lade_daten_pfeil := element;
	end;

	function lade_daten_pfeilNeu: pointer;
	var
		element_daten: ppfeilNeu_daten;
		element: ppfeilNeu;
		pz: Word;
	begin
		element_daten := ppfeilNeu_daten(lade_puffer_zeiger);
		element := New(PpfeilNeu, Init(s2l(element_daten^.startpos), s2l(element_daten^.startpos), element_daten^.l_farbe,
			element_daten^.f_farbe, False, fenster));
		with element^ do
		begin
			startpos := s2l(element_daten^.startpos);
			endpos := s2l(element_daten^.endpos);
			s_s^.st := element_daten^.s_s;
			e_s^.st := element_daten^.e_s;
			pointer2nil(element);
			stempeln := element_daten^.stempeln;
			polar := element_daten^.polar;
			l_farbe := element_daten^.l_farbe;
			f_farbe := element_daten^.f_farbe;
			l_breite := element_daten^.l_breite;
			radius := element_daten^.radius;

			breite := element_daten^.breite;
			breite_f := element_daten^.breite_f;
			Laenge := element_daten^.laenge;
			FesteLaenge := element_daten^.Festelaenge;
			dreh_mitte := element_daten^.dreh_mitte;
			lauf_faktor := element_daten^.lauf_faktor;
			Editierbreite := element_daten^.editierbreite;

			liniendicke := element_daten^.liniendicke;{&SB102: neu}
			linienmuster := element_daten^.linienmuster;
			if not projekt_neuer_als(2.51,0) then
			begin
				liniendicke := 1;{&SB119: geändert}
				linienmuster := ps_solid;
			end;

			Name := element_daten^.Name;
			if projekt_neuer_als(4.4,21) then in_hintergrund_zeichnen := element_daten.in_hintergrund_zeichnen
			else in_hintergrund_zeichnen := False;
			if projekt_neuer_als(4.93,1) then alter_wert := element_daten^.alter_wert else alter_wert := 20;
		end;

		UnterElemente_Anzahl := element_daten^.UnterElemente_Anzahl;
		Lade_Element_Erweiterungen(Element, UnterElemente_Anzahl);
		for pz := 1 to UnterElemente_Anzahl do Lade_Block(Datei);
		{Unterelemente laden: nur wegen Aufwärtskompatibilität}

		lade_daten_pfeilNeu := element;
	end;

	function lade_daten_vektor_reihe: pointer;
	var
		element_daten: pvektor_reihe_daten;
		element_sub_daten: pvektor_reihe_sub_daten;
		sub_element: pelt_item;
		element: pvektor_reihe;
		pz, tempanzahl: Word;
	begin
		element_daten := pvektor_reihe_daten(lade_puffer_zeiger);
		element := New(Pvektor_reihe, Init(s2l(element_daten^.startpos), s2l(element_daten^.startpos), element_daten^.l_farbe,
			element_daten^.f_farbe, False, fenster));
		with element^ do
		begin
			startpos := s2l(element_daten^.startpos);
			endpos := s2l(element_daten^.endpos);
			s_s^.st := element_daten^.s_s;
			e_s^.st := element_daten^.e_s;
			pointer2nil(element);
      stempeln := element_daten^.stempeln;
      polar := element_daten^.polar;
      l_farbe := element_daten^.l_farbe;
			f_farbe := element_daten^.f_farbe;
      l_breite := element_daten^.l_breite;
			liniendicke := l_breite;
			radius := element_daten^.radius;

      Element_anzahl := element_daten^.element_anzahl;
      Element_Anzahlbez := element_daten^.element_anzahlbez;
			reihe_endpos := s2l(element_daten^.reihe_endpos);
      es_s^.st := element_daten^.es_s;
      vektorkette := element_daten^.vektorkette;
      winkel_summe := element_daten^.winkel_summe;

      L_SS_breite := element_daten^.l_ss_breite;
      L_FF_breite := element_daten^.l_ff_breite;
      res_Vek_breite := element_daten^.res_vek_breite;
			L_SS_farbe := element_daten^.l_ss_farbe;
			L_FF_farbe := element_daten^.l_ff_farbe;
			res_vek_farbe := element_daten^.res_vek_farbe;
			L_SS := element_daten^.l_ss;
			L_FF := element_daten^.l_ff;
			res_vek := element_daten^.res_vek;
			Fuss := element_daten^.fuss;
			Spitze := element_daten^.spitze;

			Name := element_daten^.Name;
			if projekt_neuer_als(4.4,21) then in_hintergrund_zeichnen := element_daten.in_hintergrund_zeichnen
			else in_hintergrund_zeichnen := False;

			if projekt_neuer_als(4.4,5) then
			begin
				bild_datei := element_daten^.bild_datei;
				horizontal_gespiegelt := element_daten^.horizontal_gespiegelt;
				vertikal_gespiegelt := element_daten^.vertikal_gespiegelt;
				alt_horizontal := horizontal_gespiegelt;
				alt_vertikal := vertikal_gespiegelt;
				xoffset := element_daten^.xoffset;
				yoffset := element_daten^.yoffset;
			end
			else
			begin
				bild_datei := '';
				horizontal_gespiegelt := False;
				vertikal_gespiegelt := False;
				alt_horizontal := False;
				alt_vertikal := False;
				xoffset := 0;
				yoffset := 0;
			end;

			if projekt_neuer_Als(4.4,29) then
			begin
				linienmuster := element_daten^.linienmuster;
			end;

			if projekt_neuer_als(4.9, 21) then reihe_endpos := element_daten^.reihe_endpos_long;

			for pz := 3 downto 0 do Reihe^.Free(Reihe^.at(pz));
		end;

		tempanzahl := element_daten^.element_anzahl;
		unterelemente_anzahl := element_daten^.unterelemente_anzahl;{Unterelemente laden}
		for pz := 1 to tempanzahl do
		begin
			element_sub_daten := lade_block(datei);
			dec(unterelemente_anzahl);
			element^.Reihe^.insert(new(PElt_Item, INIT(element_sub_daten^.elt_nr, s2l(element_sub_daten^.s_sr.pos_),
				s2l(element_sub_daten^.e_sr.pos_), element^.l_farbe, element^.f_farbe, False)));
			with pelt_item(element^.reihe^.at(pz - 1))^ do
			begin
				s_sr^.st_r.pos_ := s2l(element_sub_daten^.s_sr.pos_);
				e_sr^.st_r.pos_ := s2l(element_sub_daten^.e_sr.pos_);
				typ := element_sub_daten^.typ;
				s_sr^.st_r.pos_alt := s_sr^.st_r.pos_;
				e_sr^.st_r.pos_alt := e_sr^.st_r.pos_;
				s_sr^.st_r.posr_.x := s_sr^.st_r.pos_.x;
				s_sr^.st_r.posr_.y := s_sr^.st_r.pos_.y;
				e_sr^.st_r.posr_.x := e_sr^.st_r.pos_.x;
				e_sr^.st_r.posr_.y := e_sr^.st_r.pos_.y;
				s_sr^.st_r.posr_alt := s_sr^.st_r.posr_;
				e_sr^.st_r.posr_alt := e_sr^.st_r.posr_;
{      s_sR^:=element_sub_daten^.s_sr;
				e_sR^:=element_sub_daten^.e_sr;}
			end;
		end;

		element^.element_anzahl := tempanzahl;
		element^.element_anzahl_neu := tempanzahl;

		if element^.bild_datei <> '' then
		begin
			datei_abtrennen(datei, td + '\rv' + stri(element^.bitmap_nr) + '.tmp');{Unterelemente laden}
			dec(unterelemente_anzahl);
			element^.bild := tbitmap.Create;
			element^.maske_erstellen;
			element^.spiegeln(False, False);
		end;

		Lade_Element_Erweiterungen(Element, UnterElemente_Anzahl);
		for pz := 1 to UnterElemente_Anzahl do Lade_Block(Datei);
		{restliche Unterelemente laden: nur wegen Aufwärtskompatibilität}

		lade_daten_vektor_reihe := element;
	end;

	function lade_daten_grossanzeige: pointer;
  var
		element_daten: pgrossanzeige_daten;
		element: pgrossanzeige;
		pz: Word;
  begin
		element_daten := pgrossanzeige_daten(lade_puffer_zeiger);
    element := New(Pgrossanzeige, Init(s2l(element_daten^.startpos), s2l(element_daten^.startpos), element_daten^.l_farbe,
      element_daten^.f_farbe, False, fenster));
    with element^ do
		begin
			startpos := s2l(element_daten^.startpos);
			endpos := s2l(element_daten^.endpos);
			s_s^.st := element_daten^.s_s;
      e_s^.st := element_daten^.e_s;
			pointer2nil(element);
			stempeln := element_daten^.stempeln;
      polar := element_daten^.polar;
      l_farbe := element_daten^.l_farbe;
      f_farbe := element_daten^.f_farbe;
      l_breite := element_daten^.l_breite;
      radius := element_daten^.radius;

      aus_var := element_daten^.aus_var;
			eigen := element_daten^.eigen;
      strpcopy(eigen.variable, aus_var.name);
      ZahlPos := s2l(element_daten^.zahlpos);
			Stift := element_daten^.stift;
			verhaeltnis := element_daten^.verhaeltnis;

      Name := element_daten^.Name;
    end;

    UnterElemente_Anzahl := element_daten^.UnterElemente_Anzahl;
		Lade_Element_Erweiterungen(Element, UnterElemente_Anzahl);
    for pz := 1 to UnterElemente_Anzahl do Lade_Block(Datei);
		{Unterelemente laden: nur wegen Aufwärtskompatibilität}

		lade_daten_grossanzeige := element;
	end;

	function lade_daten_schieber: pointer;
	var
    element_daten: pschieber_daten;
		element: pschieber;
		pz: Word;
		rect: trect;
    w, h, t: Integer;
  begin
    element_daten := pschieber_daten(lade_puffer_zeiger);
    element := New(Pschieber, Init(s2l(element_daten^.startpos), s2l(element_daten^.startpos), element_daten^.l_farbe,
      element_daten^.f_farbe, False, element_daten^.eigen.schiebertyp, fenster, True));
    with element^ do
    begin
			startpos := s2l(element_daten^.startpos);
			endpos := s2l(element_daten^.endpos);
      s_s^.st := element_daten^.s_s;
      e_s^.st := element_daten^.e_s;
      pointer2nil(element);
      stempeln := element_daten^.stempeln;
			polar := element_daten^.polar;
			l_farbe := element_daten^.l_farbe;
      f_farbe := element_daten^.f_farbe;
      l_breite := element_daten^.l_breite;
			radius := element_daten^.radius;

      sx := element_daten^.sx;
			sy := element_daten^.sy;
      sw := element_daten^.sw;
      sh := element_daten^.sh;
      eigen := element_daten^.eigen;
      Stift := element_daten^.stift;
			Position := element_daten^.position;
			Textbreite := element_daten^.textbreite;
      LDist := element_daten^.ldist;
      RDist := element_daten^.rdist;
      schrifthoehe := element_daten^.schrifthoehe;

			Name := element_daten^.Name;

			if projekt_neuer_als(4.4,14) then
      begin
        strcopy(kommentar2, element_daten.kommentar2);
				strcopy(linkestellung, element_daten.linkestellung);
        strcopy(rechtestellung, element_daten.rechtestellung);
      end
      else
      begin
        kommentar2 := '';
				linkestellung := '0';
        rechtestellung := '1';
      end;

			if eigen.Schiebertyp <> id_Schieber then
			begin
				Eigen.Teilung := 1;
				eigen.maxwert := 1;
      end;

      if projekt_neuer_als(4.6,2) then
			begin
        startschieber := element_daten^.startschieber;
      end
      else startschieber := False;

      if not Eigen.Horizontal then Position := Eigen.Teilung - Position;
			LDist := sx - Startpos.X;
      RDist := Endpos.X - sx - sw;
      Nur_Wert := False;
			s_schieber.init(fenster, element, 4111,sx, sy, sw, sh, eigen.horizontal, eigen.schiebertyp);
      s_schieber.max := eigen.teilung;
			s_schieber.position := position;
    end;

		UnterElemente_Anzahl := element_daten^.UnterElemente_Anzahl;
    Lade_Element_Erweiterungen(Element, UnterElemente_Anzahl);
		for pz := 1 to UnterElemente_Anzahl do Lade_Block(Datei);
    {Unterelemente laden: nur wegen Aufwärtskompatibilität}

		lade_daten_schieber := element;
	end;

	function lade_daten_graph: pointer;
	var
		element_daten: pgraph_daten;
		element_sub_daten: pgraph_sub_daten;
		element: pgrafenfenster;
		pz: Word;
	begin
		element_daten := pgraph_daten(lade_puffer_zeiger);
		element := New(pgrafenfenster, Init(s2l(element_daten^.startpos), s2l(element_daten^.startpos), element_daten^.l_farbe,
			element_daten^.f_farbe, False, fenster));
		with element^ do
		begin
      startpos := s2l(element_daten^.startpos);
      endpos := s2l(element_daten^.endpos);
      s_s^.st := element_daten^.s_s;
      e_s^.st := element_daten^.e_s;
      pointer2nil(element);
			stempeln := element_daten^.stempeln;
      polar := element_daten^.polar;
			l_farbe := element_daten^.l_farbe;
      f_farbe := element_daten^.f_farbe;
      l_breite := element_daten^.l_breite;
      radius := element_daten^.radius;

      eigen := element_daten^.eigen;

			eigen.scale_x := False;
      eigen.scale_y := False;

			maxvar := element_daten^.maxvar;
      anzgraf := element_daten^.anzgraf;
      standard := element_daten^.standard;
			standard_typ := element_daten^.standard_typ;
      standard_color := element_daten^.standard_color;

			Name := element_daten^.Name;

			for pz := 1 to 3 do
      begin
				startpunkt_x[pz] := element_daten^.startpunkt_x[pz];
        startpunkt_y[pz] := element_daten^.startpunkt_y[pz];
        endpunkt_x[pz] := element_daten^.endpunkt_x[pz];
        endpunkt_y[pz] := element_daten^.endpunkt_y[pz];
        startpunkt_ok[pz] := element_daten^.startpunkt_ok[pz];
        endpunkt_ok[pz] := element_daten^.endpunkt_ok[pz];
			end;
			for pz := 1 to 5 do darstellung[pz] := element_daten^.darstellung[pz];
    end;

		unterelemente_anzahl := element_daten^.unterelemente_anzahl;{Unterelemente laden}
    for pz := 1 to max do if element^.eigen.graphauswahl[pz] then
			begin
        element_sub_daten := lade_block(datei);
				dec(unterelemente_anzahl);
				with element^ do
        begin
          graf_data[pz] := element_sub_daten^.graf_data;
					graf_ident[pz] := element_sub_daten^.graf_ident;
        end;
      end;

    Lade_Element_Erweiterungen(Element, UnterElemente_Anzahl);
		for pz := 1 to UnterElemente_Anzahl do Lade_Block(Datei);
    {restliche Unterelemente laden: nur wegen Aufwärtskompatibilität}

    lade_daten_graph := element;
	end;

	function lade_daten_zeigerinstrument: pointer;
	var
		element_daten: pzeigerinstrument_daten;
		element: pzeiger;
		pz: Word;
	begin
		element_daten := pzeigerinstrument_daten(lade_puffer_zeiger);
		element := New(pzeiger, Init(s2l(element_daten^.startpos), s2l(element_daten^.startpos), element_daten^.l_farbe,
			element_daten^.f_farbe, False, fenster));
		with element^ do
		begin
			startpos := s2l(element_daten^.startpos);
			endpos := s2l(element_daten^.endpos);
			s_s^.st := element_daten^.s_s;
			e_s^.st := element_daten^.e_s;
			pointer2nil(element);
      stempeln := element_daten^.stempeln;
			polar := element_daten^.polar;
      l_farbe := element_daten^.l_farbe;
      f_farbe := element_daten^.f_farbe;
			l_breite := element_daten^.l_breite;
      radius := element_daten^.radius;

      aus_var := element_daten^.aus_var;
			eigen := element_daten^.eigen;
      strpcopy(eigen.variable, aus_var.Name);
      xc := element_daten^.xc;
      yc := element_daten^.yc;
			sinus_l := element_daten^.sinus_l;
      cosinus_l := element_daten^.cosinus_l;

			Name := element_daten^.Name;
		end;

		UnterElemente_Anzahl := element_daten^.UnterElemente_Anzahl;
		Lade_Element_Erweiterungen(Element, UnterElemente_Anzahl);
		for pz := 1 to UnterElemente_Anzahl do Lade_Block(Datei);
		{Unterelemente laden: nur wegen Aufwärtskompatibilität}

		lade_daten_zeigerinstrument := element;
	end;

	function lade_daten_balken: pointer;
	var
    element_daten: pbalken_daten;
		element: pbalken;
		pz: Word;
	begin
    element_daten := pbalken_daten(lade_puffer_zeiger);
    element := New(Pbalken, Init(s2l(element_daten^.startpos), s2l(element_daten^.startpos), element_daten^.l_farbe,
			element_daten^.f_farbe, False, fenster));
    with element^ do
    begin
      startpos := s2l(element_daten^.startpos);
			endpos := s2l(element_daten^.endpos);
			s_s^.st := element_daten^.s_s;
      e_s^.st := element_daten^.e_s;
      pointer2nil(element);
      stempeln := element_daten^.stempeln;
			polar := element_daten^.polar;
			l_farbe := element_daten^.l_farbe;
			f_farbe := element_daten^.f_farbe;
      l_breite := element_daten^.l_breite;
			radius := element_daten^.radius;

      aus_var := element_daten^.aus_var;
      eigen := element_daten^.eigen;
      strpcopy(eigen.variable, aus_var.name);
			graf_data := element_daten^.graf_data;
      xc := element_daten^.xc;
			yc := element_daten^.yc;

			Name := element_daten^.Name;

      if Projekt_Neuer_Als(4.7, 6) then BezeichnerObenRechts := Element_Daten^.BezeichnerObenRechts
			else BezeichnerObenRechts := True;
		end;

		UnterElemente_Anzahl := element_daten^.UnterElemente_Anzahl;
		Lade_Element_Erweiterungen(Element, UnterElemente_Anzahl);
    for pz := 1 to UnterElemente_Anzahl do Lade_Block(Datei);
    {Unterelemente laden: nur wegen Aufwärtskompatibilität}

    lade_daten_balken := element;
	end;

	function lade_daten_benutzer_bitmap: pointer;
  var 
		element_daten: pbenutzer_bitmap_daten;
		element: pbenutzer_bitmap;
    pz: Word;
  begin
    element_daten := pbenutzer_bitmap_daten(lade_puffer_zeiger);
    element := New(Pbenutzer_bitmap, Init(s2l(element_daten^.startpos), s2l(element_daten^.startpos), element_daten^.l_farbe,
      element_daten^.f_farbe, False, fenster));
		with element^ do
    begin
      startpos := s2l(element_daten^.startpos);
			endpos := s2l(element_daten^.endpos);
      s_s^.st := element_daten^.s_s;
      e_s^.st := element_daten^.e_s;
			pointer2nil(element);
      stempeln := element_daten^.stempeln;
      polar := element_daten^.polar;
			l_farbe := element_daten^.l_farbe;
      f_farbe := element_daten^.f_farbe;
			l_breite := element_daten^.l_breite;
      radius := element_daten^.radius;

			bild_datei := element_daten^.bild_datei;
      horizontal_gespiegelt := element_daten^.horizontal_gespiegelt;
			vertikal_gespiegelt := element_daten^.vertikal_gespiegelt;
      alt_horizontal := horizontal_gespiegelt;
			alt_vertikal := vertikal_gespiegelt;

      Name := element_daten^.Name;
			if projekt_neuer_als(4.4,21) then in_hintergrund_zeichnen := element_daten.in_hintergrund_zeichnen
			else in_hintergrund_zeichnen := s_s.st.typ = fixiert;
    end;

    datei_abtrennen(datei, td + '\bmp' + stri(element^.bitmap_nr) + '.tmp');{Unterelemente laden}
    dec(element_daten^.unterelemente_anzahl);

		UnterElemente_Anzahl := element_daten^.UnterElemente_Anzahl;
		Lade_Element_Erweiterungen(Element, UnterElemente_Anzahl);
		for pz := 1 to UnterElemente_Anzahl do Lade_Block(Datei);
		{Unterelemente laden: nur wegen Aufwärtskompatibilität}

		element^.maske_erstellen;
		element^.spiegeln(False, False);

    lade_daten_benutzer_bitmap := element;
	end;

	function lade_daten_unbekanntes_element: pointer;
	var
		element_daten: preines_element_daten;
		element: pzrechteck;
		pz: Word;
	begin
		element_daten := preines_element_daten(lade_puffer_zeiger);
		element := New(Pzrechteck, Init(s2l(element_daten^.startpos), s2l(element_daten^.startpos), f_schwarz,
			f_rot, False, fenster));
		with element^ do
		begin
			startpos := s2l(element_daten^.startpos);
			endpos := s2l(element_daten^.endpos);
			s_s^.st := element_daten^.s_s;
			e_s^.st := element_daten^.e_s;
			pointer2nil(element);
			stempeln := element_daten^.stempeln;
			polar := element_daten^.polar;
			l_farbe := f_schwarz;
			f_farbe := f_rot;
			l_breite := element_daten^.l_breite;
			radius := element_daten^.radius;

			liniendicke := 1;{&SB102: neu}
			linienmuster := ps_dot;

			Name := element_daten^.Name;
			if projekt_neuer_als(4.4,21) then in_hintergrund_zeichnen := element_daten.in_hintergrund_zeichnen
			else in_hintergrund_zeichnen := (s_s.st.typ = fixiert) and (e_s.st.typ = fixiert);
		end;

		UnterElemente_Anzahl := element_daten^.UnterElemente_Anzahl;
		Lade_Element_Erweiterungen(Element, UnterElemente_Anzahl);
		for pz := 1 to UnterElemente_Anzahl do Lade_Block(Datei);
		{Unterelemente laden: nur wegen Aufwärtskompatibilität}

		lade_daten_unbekanntes_element := element;
	end;

	function lade_daten_dreieck: pointer;{&SB99: neu}
	var
		element_daten: pdreieck_daten;
		element: pdreieck;
		pz: Word;
	begin
		element_daten := pdreieck_daten(lade_puffer_zeiger);
		element := New(Pdreieck, Init(s2l(element_daten^.startpos), s2l(element_daten^.startpos), element_daten^.l_farbe,
			element_daten^.f_farbe, False, fenster));
		with element^ do
		begin
			startpos := s2l(element_daten^.startpos);
			endpos := s2l(element_daten^.endpos);
			s_s^.st := element_daten^.s_s;
			e_s^.st := element_daten^.e_s;
			pointer2nil(element);
			stempeln := element_daten^.stempeln;
			polar := element_daten^.polar;
			l_farbe := element_daten^.l_farbe;
			f_farbe := element_daten^.f_farbe;
			l_breite := element_daten^.l_breite;
			radius := element_daten^.radius;

			winkel_links := element_daten^.winkel_links;

			liniendicke := element_daten^.liniendicke;{&SB102: neu}
			linienmuster := element_daten^.linienmuster;

			Name := element_daten^.Name;
			if projekt_neuer_als(4.4,21) then in_hintergrund_zeichnen := element_daten.in_hintergrund_zeichnen
			else in_hintergrund_zeichnen := (s_s.st.typ = fixiert) and (e_s.st.typ = fixiert);
		end;

		UnterElemente_Anzahl := element_daten^.UnterElemente_Anzahl;
		Lade_Element_Erweiterungen(Element, UnterElemente_Anzahl);
		for pz := 1 to UnterElemente_Anzahl do Lade_Block(Datei);
		{Unterelemente laden: nur wegen Aufwärtskompatibilität}

		lade_daten_dreieck := element;
	end;

	function lade_daten_video: pointer;{&SB99: neu}
	var
		element_daten: pvideo_daten;
		element: pvideo;
		pz: Word;
		Exists: Boolean;
	begin
		element_daten := pvideo_daten(lade_puffer_zeiger);
		element := New(Pvideo, Init(s2l(element_daten^.startpos), s2l(element_daten^.startpos), element_daten^.l_farbe,
			element_daten^.f_farbe, False, fenster));
		with element^ do
		begin
			startpos := s2l(element_daten^.startpos);
			endpos := s2l(element_daten^.endpos);
			s_s^.st := element_daten^.s_s;
			e_s^.st := element_daten^.e_s;
			pointer2nil(element);
			stempeln := element_daten^.stempeln;
			polar := element_daten^.polar;
			l_farbe := element_daten^.l_farbe;
			f_farbe := element_daten^.f_farbe;
			l_breite := element_daten^.l_breite;
			radius := element_daten^.radius;

			VideoDatei := element_daten^.VideoDatei;
			Video_Breite := element_daten^.Video_Breite;
			Video_Hoehe := element_daten^.Video_Hoehe;
			VideoOriginalgroesse := element_daten^.VideoOriginalgroesse;

			Name := element_daten^.Name;
			in_hintergrund_zeichnen := False;

			if VideoDatei <> '' then
			begin
				Exists := True;
				VideoDatei := GetDirFromFile(lade_verzeichnis) + '\' + GetNameFromFile(VideoDatei);
				if not FileExists(VideoDatei) then FindFileInSubDirs(VideoDatei);
				if not ErstelleVideo then	MessageDlg('Das Video "' + GetNameFromFile(VideoDatei) + '" für das Animationselement "' + Name + '" wurde weder im Projektverzeichnis noch in dessen Unterverzeichnissen gefunden und kann daher nicht dargestellt werden.', mtError, [mbOK], 0);
			end;

			if Projekt_Neuer_Als(4.91, 1) then
			begin
				VideoCounter := Element_Daten^.VideoCounter;
				if cVideo.FrameCount > 0 then cVideo.Seek(Round(VideoCounter));
				StartFrame := Element_Daten^.StartFrame;
			end;
		end;

		UnterElemente_Anzahl := element_daten^.UnterElemente_Anzahl;
		Lade_Element_Erweiterungen(Element, UnterElemente_Anzahl);
		for pz := 1 to UnterElemente_Anzahl do Lade_Block(Datei);
		{Unterelemente laden: nur wegen Aufwärtskompatibilität}

		lade_daten_video := element;
	end;

begin
	lade_puffer_zeiger := lade_block(datei);
	element_typ_daten := pelement_typ_daten(lade_puffer_zeiger)^;
	geladenes_element := NIL;
	case element_typ_daten.typ of
		id_ed_zlinie, id_ed_zrechteck, id_ed_kreis, id_ed_uhr: geladenes_element := lade_daten_pelement;
		id_ed_vektor: geladenes_element := lade_daten_vektor;
		id_ed_feder: geladenes_element := lade_daten_feder;
		id_ed_Widerstandkette: geladenes_element := lade_daten_widerstandkette;
		id_ed_text: geladenes_element := lade_daten_text;
		id_ed_skala: geladenes_element := lade_daten_skala;
		id_ed_bitmap: geladenes_element := lade_daten_bitmap;
		id_ed_pfeil: geladenes_element := lade_daten_pfeil;
		id_ed_pfeilNeu: geladenes_element := lade_daten_pfeilNeu;
		id_ed_vektor_Reihe: geladenes_element := lade_daten_vektor_reihe;{&SB72: wieder aktiviert}
		id_ed_grossanzeige: geladenes_element := lade_daten_grossanzeige;
		id_ed_schieber: geladenes_element := lade_daten_schieber;
		id_ed_graph: geladenes_element := lade_daten_graph;
		id_ed_zeigerinstrument: geladenes_element := lade_daten_zeigerinstrument;
		id_ed_balken: geladenes_element := lade_daten_balken;
		id_ed_benutzer_bitmap: geladenes_element := lade_daten_benutzer_bitmap;

		id_ed_dreieck: geladenes_element := lade_daten_dreieck;{&SB99: neu}
		id_ed_video: geladenes_element := lade_daten_video;
	end;
	if geladenes_element = NIL then geladenes_element := lade_daten_unbekanntes_element;

  if not projekt_neuer_als(4.1,0) then
	begin
    if pelement(geladenes_element).s_s.st.typ = absolut then pelement(geladenes_element).s_s.st.ref_index := -1;
    if (pelement(geladenes_element).e_s.st.typ = absolut) and //wegen Vektor-Import für Versionen <=4.0
			not ((pelement(geladenes_element).typ = ed_vektor) and (pelement(geladenes_element).e_s.st.xskaltyp = nicht)) then pelement(geladenes_element).e_s.st.ref_index := -1;

		if pelement(geladenes_element).typ = ed_vektor_reihe then if pvektor_reihe(geladenes_element).es_s.st.typ = absolut then pvektor_reihe(geladenes_element).es_s.st.ref_index := -1;
    pelement(geladenes_element).Name := pakmaform.getNewElementName(pelement(geladenes_element));
	end;

  if (pelement(geladenes_element).typ = ed_schieber) and not projekt_neuer_als(4.4,14) then pelement(geladenes_element).Name := pakmaform.getNewElementName(pelement(geladenes_element));

  if (pelement(geladenes_element).e_s.st.typ = absolut) and //wegen Vektor-Import für Versionen <=4.0
    ((pelement(geladenes_element).typ = ed_vektor) and (pelement(geladenes_element).e_s.st.xskaltyp = nicht)) then pelement(geladenes_element).e_s.st.xskaltyp := bereich;
  if (pelement(geladenes_element).e_s.st.typ = absolut) and //wegen Vektor-Import für Versionen <=4.0
    ((pelement(geladenes_element).typ = ed_vektor) and (pelement(geladenes_element).e_s.st.yskaltyp = nicht)) then pelement(geladenes_element).e_s.st.yskaltyp := bereich;

  if (pelement(geladenes_element).s_s.st.typ = absolut) and (pelement(geladenes_element).s_s.st.xskaltyp = bereich) and
    not ((pelement(geladenes_element).s_s.st.xbez = konst) and not pelement(geladenes_element).s_s.st.null_noch_setzen) then
    pelement(geladenes_element).s_s.st.f_x := pelement(geladenes_element).s_s.st.f_x * 600 / 465;
  if pelement(geladenes_element).typ = ed_vektor_reihe then
  begin
    if (pvektor_reihe(geladenes_element).es_s.st.typ = absolut) and (pvektor_reihe(geladenes_element).es_s.st.xskaltyp = bereich) and not ((pvektor_reihe(geladenes_element).es_s.st.xbez = konst) and not 
      pvektor_reihe(geladenes_element).es_s.st.null_noch_setzen) then pvektor_reihe(geladenes_element).es_s.st.f_x := pvektor_reihe(geladenes_element).es_s.st.f_x * 600 / 465;
	end
  else if (pelement(geladenes_element).e_s.st.typ = absolut) and (pelement(geladenes_element).e_s.st.xskaltyp = bereich) and
		not ((pelement(geladenes_element).e_s.st.xbez = konst) and not pelement(geladenes_element).e_s.st.null_noch_setzen) then
		pelement(geladenes_element).e_s.st.f_x := pelement(geladenes_element).e_s.st.f_x * 600 / 465;

  if pelement(geladenes_element).typ = ed_vektor then with pelement(geladenes_element)^ do
		begin
      if e_s.st.xbez = konstant then e_s.st.xbez := konst;
			if e_s.st.ybez = konstant then e_s.st.ybez := konst;
    end;

  if not projekt_neuer_als(4.1,0) and (pelement(geladenes_element).typ = ed_vektor) then with pelement(geladenes_element)^ do
		begin
      if e_s.st.xbez = konst then
      begin
        loaddata(e_s.st.xskal, n, b, minval, maxval);
        intervall := abs(maxval - minval);
        e_s.st.f_xb := e_s.st.f_xb / intervall * (bildprozx * 600);
        e_s.st.f_x := e_s.st.f_xb;
      end;
      if e_s.st.ybez = konst then
      begin
        loaddata(e_s.st.yskal, n, b, minval, maxval);
        intervall := abs(maxval - minval);
        e_s.st.f_yb := e_s.st.f_yb / intervall * (bildprozy * 465);
        e_s.st.f_y := e_s.st.f_yb;
      end;
    end;

	if not projekt_neuer_als(4.1,0) then
	begin
		if (pelement(geladenes_element).s_s.st.typ = absolut) and not pelement(geladenes_element).s_s.st.null_noch_setzen then
		begin
			if pelement(geladenes_element).s_s.st.xbez = konst then pelement(geladenes_element).s_s.st.f_x := 0;
			if pelement(geladenes_element).s_s.st.ybez = konst then pelement(geladenes_element).s_s.st.f_y := 0;
		end;
		if pelement(geladenes_element).typ = ed_vektor_reihe then
		begin
			if (pvektor_reihe(geladenes_element).es_s.st.typ = absolut) and not pvektor_reihe(geladenes_element).es_s.st.null_noch_setzen then
			begin
				if pvektor_reihe(geladenes_element).es_s.st.xbez = konst then pvektor_reihe(geladenes_element).es_s.st.f_x := 0;
				if pvektor_reihe(geladenes_element).es_s.st.ybez = konst then pvektor_reihe(geladenes_element).es_s.st.f_y := 0;
			end;
		end
		else
		begin
			if (pelement(geladenes_element).typ <> ed_vektor) and (pelement(geladenes_element).e_s.st.typ = absolut) and not pelement(geladenes_element).e_s.st.null_noch_setzen then
			begin
				if pelement(geladenes_element).e_s.st.xbez = konst then pelement(geladenes_element).e_s.st.f_x := 0;
				if pelement(geladenes_element).e_s.st.ybez = konst then pelement(geladenes_element).e_s.st.f_y := 0;
			end;
		end;
	end;

	if not projekt_neuer_als(4.4,35) then
	begin
		if (pelement(geladenes_element).s_s.st.typ = absolut) and not pelement(geladenes_element).s_s.st.null_noch_setzen and (pelement(geladenes_element).s_s.st.ref_index = -1) then
		begin
			if pelement(geladenes_element).s_s.st.xbez = konst then pelement(geladenes_element).s_s.st.null.x := pelement(geladenes_element).startpos.x;
			if pelement(geladenes_element).s_s.st.ybez = konst then pelement(geladenes_element).s_s.st.null.y := pelement(geladenes_element).startpos.y;
		end;
		if pelement(geladenes_element).typ = ed_vektor_reihe then
		begin
			if (pvektor_reihe(geladenes_element).es_s.st.typ = absolut) and not pvektor_reihe(geladenes_element).es_s.st.null_noch_setzen and (pvektor_reihe(geladenes_element).es_s.st.ref_index = -1) then
			begin
				if pvektor_reihe(geladenes_element).es_s.st.xbez = konst then pvektor_reihe(geladenes_element).es_s.st.null.x := pvektor_reihe(geladenes_element).reihe_endpos.x;
				if pvektor_reihe(geladenes_element).es_s.st.ybez = konst then pvektor_reihe(geladenes_element).es_s.st.null.y := pvektor_reihe(geladenes_element).reihe_endpos.y;
			end;
		end
		else
		begin
			if (pelement(geladenes_element).e_s.st.typ = absolut) and not pelement(geladenes_element).e_s.st.null_noch_setzen and (pelement(geladenes_element).e_s.st.ref_index = -1) then
			begin
				if pelement(geladenes_element).e_s.st.xbez = konst then pelement(geladenes_element).e_s.st.null.x := pelement(geladenes_element).endpos.x;
				if pelement(geladenes_element).e_s.st.ybez = konst then pelement(geladenes_element).e_s.st.null.y := pelement(geladenes_element).endpos.y;
			end;
		end;
	end;

	if not projekt_neuer_als(4.7, 15) then
	begin
		pelement(geladenes_element).s_s.st.ref_pol := False;
		pelement(geladenes_element).e_s.st.ref_pol := False;
		if pelement(geladenes_element).Typ = ed_Vektor_Reihe then PVektor_Reihe(geladenes_element).es_s.st.ref_pol := False;
	end;

	lade_daten_element := geladenes_element;
end;

initialization
	begin
		pakma_version := 4.94;{Versionsnummer dieser Pakma-Version; muß bei Bedarf aktualisiert werden} {&SB99: geändert}
		pakma_build := 2;
	end;
end.
