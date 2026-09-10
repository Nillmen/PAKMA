unit fpakout;

interface

uses
	Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs, msutils, elemente,
	Menus, ExtCtrls, ExtDlgs, pakglob, Buttons, dcAVI, math;

type
	Tgedit = class(TForm)
    popelemente: TPopupMenu;
    pmNachvorne: TMenuItem;
    pmNachhinten: TMenuItem;
    pmEigenschaften: TMenuItem;
    pmStempeln: TMenuItem;
    speicherndialog: TSavePictureDialog;
		N1: TMenuItem;
    pmAusschneiden: TMenuItem;
		pmKopieren: TMenuItem;
    pmVerschiebenzuEbene: TMenuItem;
		N2: TMenuItem;
    pmBereichsgrenzen: TMenuItem;
    pmGanznachhinten: TMenuItem;
    pmGanznachvorne: TMenuItem;
		procedure FormCreate(Sender: TObject);
    procedure FormClose(Sender: TObject; var Action: TCloseAction);
		procedure FormPaint(Sender: TObject);
		procedure FormMouseDown(Sender: TObject; Button: TMouseButton;
			Shift: TShiftState; X, Y: Integer);
		procedure FormResize(Sender: TObject);
		procedure FormMouseMove(Sender: TObject; Shift: TShiftState; X,
			Y: Integer);
		procedure FormMouseUp(Sender: TObject; Button: TMouseButton;
			Shift: TShiftState; X, Y: Integer);
		procedure FormActivate(Sender: TObject);
		procedure pmEigenschaftenClick(Sender: TObject);
		procedure popelementePopup(Sender: TObject);
		procedure FormDblClick(Sender: TObject);
		procedure pmStempelnClick(Sender: TObject);
		procedure pmNachvorneClick(Sender: TObject);
		procedure pmNachhintenClick(Sender: TObject);
		procedure FormDeactivate(Sender: TObject);
		procedure FormKeyDown(Sender: TObject; var Key: Word;
			Shift: TShiftState);
		procedure FormKeyPress(Sender: TObject; var Key: Char);
		procedure pmAusschneidenClick(Sender: TObject);
		procedure pmKopierenClick(Sender: TObject);
		procedure FormDestroy(Sender: TObject);
		procedure pmBereichsgrenzenClick(Sender: TObject);
    procedure FormKeyUp(Sender: TObject; var Key: Word;
      Shift: TShiftState);
    procedure pmGanznachhintenClick(Sender: TObject);
    procedure pmGanznachvorneClick(Sender: TObject);
	private
		procedure zeichne_gitter(ncanvas: tcanvas);
		{ Private-Deklarationen }
	public
		ignoreclick: Boolean;
		liniendicke, linienmuster: Byte;{&SB102: neu}
		titel: String[255];{Titel des Ausgabefensters}
		fenster_status: Longint;{Status des Fensters}
		rangfolge_nr: Byte;{Platzierung des Fensters in der Fensterliste}
		ausgabe_nr: Word;{Nummer des Fensters}
		animations_bitmap, animations_altbitmap, hintergrund_bitmap, hintergrund_altbitmap: hbitmap;
		animations_canvas, hintergrund_canvas: tcanvas;
		bild_bitmap: tbitmap;
		Animations_DC, Hintergrund_DC, Bild_DC: HDC;{HDC's f¸r Zwischenspeicher und Hintergrundbild}
		Bild_gespeichert: Byte;{Status, ob Hintergrundbild gespeichert wurde}
		Bild_Datei: String[250];{Dateiname des Hintergrundbildes}
		Bild_Datum: Longint;{Datum der Hintergrundbild-Datei}
		Bild_id: Byte;{ID-Nummer des Hintergrundbildes beim Abspeichern}
		Bild_Status: Byte;{Status, ob Bild existiert bzw. angezeigt wird}
		Bild_Typ: Byte;{Typ des Bildes: BMP oder GIF}
		Bild_x, Bild_y: Integer;{obere linke Ecke des Hintergrundbildes}
		Bild_Breite, Bild_Hoehe: Word;{Breite und Hˆhe des Hintergrundbildes}
		angeordnet: Boolean;{Flag, ob Fenster schon angeordnet wurde}
		erste_bewegung: Boolean;{Flag, ob gerade angefangen, Element zu bewegen}
		zeichnen: Boolean;{Flag, ob Neuzeichnen tats‰chlich nˆtig ist}
		aendern: Boolean;{Flag, ob Zugriff auf Anim-El. erlaubt ist}
    zwischenspeichern: Boolean;{Flag, ob Zwischenspeicher benutzt werden oder Schnellaufbau}
    nicht_paint: Boolean;{Flag, ob Fenster mit Paint komplett neu gezeichnet werden soll}
		nicht_aktualisieren: Boolean;{Flag, ob Fenster w‰hrend des Projekts aktualisiert werden soll;
																							dies ist immer der Fall - auﬂer wenn es minimiert ist}
    auf_bildschirm: Boolean;{Flag, ob bei Paint wirklich auf den Bildschirm gezeichnet werden soll}
		altes_werkzeug, {Speichert bei Mausaktionen das aktuelle Werkzeug }
    werkzeug: TEd_Werkzeug;{aktuelles Werkzeug }
		objekt_wurde_verschoben: Boolean;{Flag nach bewegen der Maus nach WMLbuttondown}
		neu: PElement;{Neu gesetztes Element oder Element, bei dem Markierung gezogen wird }
		Position_1, {Koordinaten bei Dr¸cken der Maustaste}
		Position_2, {Koordinaten bei Bewegen und Loslassen der Maustaste}
		alte_pos_2: TPoint;{Speicher f¸r Position bei Bewegung der Maus}
		Shift_gedrueckt, Strg_gedrueckt: Boolean;{Flag f¸r Mehrfachauswahl, die durch gedr¸ckte shift-Taste mˆglich ist}
		zieh_pos: PPoint;{Pointer auf die Position, an der eine Marke angeklickt wurde}
		vers: PPoint;{Versatz, wenn am Rahmen eines Objekts gezogen wird}
		Liste: PCollectionx;{Kollektion, in der alle Elemente gespeichert werden}
    dateiname: TDateiname;{Name der Datei}
		linienfarbe, {Linienfarbe f¸r neu zu setzende Elemente}
    fuellfarbe: TcoloR;{F¸llfarbe f¸r neu zu setzende Elemente}
		fensterzeiger: Pinteger;
		{&15}
		Bezug_graphx, bezug_graphy: Integer;{Index des Bezugsgraphen}
		bezug_index: Integer;
		bezug_punkt: TVerb_punkt;
		IstAktiv: Boolean;
		{F¸r Steuerung :}
		var_of_interest, maxvar: Word;
		varname, varbez: shortstring;

		{F¸r Vollbild-Darstellung einer Ausgabe:}
		maxwin: PElement;

		{%PK Variable f¸r Stempell‰nge}
		stempel_ein: Boolean;
		stempel_zaehler,
		Stempelschritt: Integer;
		oldwidth, oldheight: Integer;
		EbenenGruppen: PCollectionX;
		GewaehlteEbenenGruppe: Integer;
		Ebenen: PCollectionX;
		AktiveEbene: Integer;
		BereichsgrenzenGeaendert, Abs_Nullpunkt_Justieren, Abs_Nullpunkt_Gewaehlt: Boolean;
		Abs_Nullpunkt: TPoint;

		procedure loesche_zwischenspeicherbild(ncanvas: tcanvas; hintergrundbild: Boolean); virtual;

		procedure aendern_status;

		procedure Knopf_unten;
		function ElementKopie(PEl: PElement): PElement;
		procedure Show_Beziehungen;

		{Nach ƒnderung der Bereichsgrenzen:}
		procedure UpdateRange;
		procedure Repaint(var msg: tmessage);
		procedure startvorbereitung;

		{&17}
		{******** Ver‰ndern der Art der Verbindung :}
		procedure grafpruefen;
		procedure verbindung_fixiert;
		procedure verbindung_relativ;
		procedure verbindung_absolut;
		procedure verbindung_mitbewegen;
		procedure verbindung_referenz;
		procedure verbindung_bezug;
		procedure verbindung_graphxy;
		procedure verbindung_graphx;
		procedure verbindung_graphy;
		procedure Nullpunkt_setzen;
		procedure relativen_Nullpunkt_setzen;
		procedure Nullpunkt_loeschen;
		procedure Nullpunkt_ist_gewaehlt;

		{******** Umgang mit Zwischenablage :}
		procedure kopieren;
		procedure loeschen;
		procedure ausschneiden;
		procedure einfuegen;
		procedure redraw(nauf_bildschirm: Boolean); virtual;{&SB1: neu}
		procedure paint_move(alter_bereich: trect); virtual;{&SB1: neu}
		procedure zeichne_zwischenspeicher(zu, von: tcanvas); overload; virtual; {&SB1: neu}
		procedure zeichne_zwischenspeicher(zu, von: HDC); overload; virtual; {&SB1: neu}
		procedure zeichne_zwischenspeicher_transparent(zu, von: HDC); overload;{&SB1: neu}
		procedure zeichne_zwischenspeicher_transparent(zu, von: HDC; DrawRect: TRect); overload;{&SB1: neu}
		procedure Loesche_markierungen;{Setzt markiert bei allen Objekten auf false}
		function zaehle_marken: Integer;{Pr¸ft, wieviele Marken markiert sind}
		procedure neu_zeichnen;

		procedure UpDateMenu(zeichne_elemente: Boolean);{&SB110: ge‰ndert}

		{******** Auswahl des Zeichenobjekts :}
		procedure Ob_Zeiger;
		procedure Ob_zlinie;
		procedure Ob_zRechteck;
		procedure ob_Vektor;
		procedure Ob_Feder;
		procedure Ob_Widerstandkette;
		procedure ob_kreis;
		procedure ob_uhr;
		procedure ob_text;
		procedure ob_skala;
		procedure ob_bitmap;
		procedure ob_pfeil;
		procedure ob_pfeilNeu;
		{%PK2}
		procedure ob_Vektor_Reihe;

		procedure ob_benutzer_bitmap;

		procedure ob_dreieck;
		procedure ob_video;

		{******** Ein-/Ausgabe-Elemente : }
		procedure Schieber(Schiebertyp: Integer);{&CK18a: 4 neue Prozeduren}

		{&18}
		{******** Auswahl der Farben :}
		procedure col_lschwarz;
		procedure col_lweiss;
		procedure col_lblau;
		procedure col_lrot;
		procedure col_lgruen;
		procedure col_lgelb;
		procedure col_ltuerkis;
		procedure col_lviolett;

		procedure col_fkeine;

    procedure col_fschwarz;
		procedure col_fweiss;
    procedure col_fblau;
    procedure col_frot;
		procedure col_fgruen;
		procedure col_fgelb;
    procedure col_ftuerkis;
    procedure col_fviolett;

    procedure dicke0;
    procedure dicke1;
		procedure dicke2;
		procedure dicke3;
		procedure dicke4;
		procedure art_solid;
		procedure art_dash;
		procedure art_dot;
		procedure art_dashdot;
		procedure art_dashdotdot;

		{********** Steuerung: }
		procedure GetVariabData;
		procedure OutGetMessung;
		procedure referenzen_aktualisieren;
		procedure start;
		procedure ResetVideos;
		procedure ResetPos;
		procedure ResetLoaded;		
		function GrafDatLaden: Byte;

		procedure optionen_diag;
		procedure hintergrundbild_entfernen;
		procedure hintergrundbild_exportieren;
		procedure stempeln_diag;

		procedure aktualisiere_schieber(var msg: tmessage); message pm_aktualisiere_schieber;
		procedure pmVerschiebenZuEbeneClick(Sender: TObject);
		function Zaehle_Markierte_Elemente: integer;
		procedure ResetEbenen;
		procedure SetzeTitel;
		procedure SetzeVideoIntervall(Intervall: Extended);
		procedure ZeichneVideos(IncVideoCounter: Boolean);
		{ Public-Deklarationen }
	end;

procedure standard_palette(pal: plogpalette);
procedure fenster_nach_vorne(fenster: tgedit);{&SB43: neu}

var
	gedit: Tgedit;

implementation

uses pakmain, pakconst, pakgraf, relem, fausgopt, pakbalk, paksave,
	fstempel, fdebug, feigen, anielemuebersicht,
	fneueelemente, febenen;

{$R *.DFM}

procedure Tgedit.FormCreate(Sender: TObject);
var
	s_x, s_y, abst, c: Integer;
	meldung: Tmessage;
	dateistring: String;
	dc: hdc;
	standard_pal: plogpalette;
	sz: Word;
begin
	EbenenGruppen := new(PCollectionX, Init);
	Ebenen := new(PCollectionX, Init);
  ResetEbenen;
  oldwidth := 0;
  oldheight := 0;
  ausgabe_nr := pakmaform.ausgaben.Count;
  rangfolge_nr := pakmaform.ausgaben.Count;
	pakmaform.ausgaben^.insert(self);
  angeordnet := True;
  linienfarbe := f_schwarz;
  fuellfarbe := f_schwarz;
  liniendicke := 1;
  linienmuster := ps_solid;

  aktuell_liniendicke := 1;
  aktuell_linienmuster := ps_solid;
  temp_liniendicke := 1;
  temp_linienmuster := ps_solid;

	werkzeug := ed_zeiger;

	Liste := New(PCollectionx, Init);
  vers := New(PPoint);
  alte_pos_2.x := 0;
	alte_pos_2.y := 0;
	linienfarbe := f_schwarz;
  fuellfarbe := f_weiss;
  IstAktiv := True;
  aendern := True;
	bezug_graphx := -1;
  bezug_graphy := -1;

  titel := 'Output ' + stri(ausgabe_nr + 1);
	left := 0;
	top := 0;
	Width := 600;
  Height := 300;
  strpcopy(dateiname, 'datei.anm');

  bezug_index := -1;

  objekt_wurde_verschoben := False;
  maxwin := NIL;{Keine Ausgabe in Vollbild-Darstellung}
  neu := NIL;

  stempel_ein := False;
	stempelschritt := 16;

  nicht_paint := False;
	nicht_aktualisieren := True;
  zwischenspeichern := pakmaform.global_zwischenspeichern;
  auf_bildschirm := True;
	bild_x := 0;
	bild_y := 0;
  fenster_status := sw_restore;
  bild_status := id_bild_keines;

	animations_canvas := tcanvas.Create;
  hintergrund_canvas := tcanvas.Create;

	dc := getdc(handle);
	Animations_Bitmap := createcompatiblebitmap(dc, Width, Height);
	Animations_DC := CreateCompatibleDC(DC);
	Animations_AltBitmap := SelectObject(Animations_DC, Animations_Bitmap);
	animations_canvas.handle := animations_dc;
	setbkmode(animations_dc, transparent);
	loesche_zwischenspeicherbild(animations_canvas, False);

	Hintergrund_Bitmap := createcompatiblebitmap(dc, screen.Width, screen.Height);
	Hintergrund_DC := CreateCompatibleDC(DC);
	Hintergrund_AltBitmap := SelectObject(Hintergrund_DC, Hintergrund_Bitmap);
	hintergrund_canvas.handle := hintergrund_dc;

	hintergrund_canvas.brush.color := clwhite;
	hintergrund_canvas.pen.color := clwhite;
	hintergrund_canvas.rectangle(0, 0, screen.Width, screen.Height);
	setbkmode(hintergrund_dc, transparent);

{	bild_bitmap:=0;
	bild_pal:=0;}

	releasedc(handle, dc);

	popelemente.popupcomponent := gedit;
	ignoreclick := False;
	speicherndialog.initialdir := pd;
  if not closeall then pakmaform.topausgabe := ausgabe_nr;
  pakmaform.alttopausgabe := pakmaform.topausgabe;
  if animationselementeuebersichtform.showing then animationselementeuebersichtform.Update;
	Ebenenform.Update;
  SetzeTitel;
end;

procedure Tgedit.FormClose(Sender: TObject; var Action: TCloseAction);
var
	eingabe: Longint;
	msg: tmessage;
	scr: hdc;
	alt_closeall: Boolean;
	fez: Longint;
begin
	if nicht_paint and not closeall then
	begin
		Messagedlg('Ausgabefenster d¸rfen nur geschlossen werden, wenn das Editieren der Animationselemente (Animation -> Editieren) eingeschaltet ist.', mtinformation, [mbok], 0);
		action := canone{&SB24: neu}
	end
	else
	begin
		action := cafree;
		if (Liste^.Count > 0) and not (closeall) then
		begin
			eingabe := Messagedlg({$ifdef usa}'Do You want to save the current Output Window separately?'
				{$else}{$ifdef fra}'Voulez-vous sauvegarder le tableau d''affichage sÈparÈment?'
				{$else}'Mˆchten Sie das aktuelle Ausgabefenster separat speichern?'{$endif}{$endif}, mtConfirmation, [mbYes, mbNo, mbCancel], 0);
			if (eingabe = mrYes) or (eingabe = mrCancel) then action := canone
			else
			begin
				action := cafree;
				glob_changed := True;
			end;
		end;
	end;
	if action = cafree then
	begin
		if fileexists(td + '\bild' + stri(ausgabe_nr) + '.tmp') then datei_loeschen(td + '\bild' + stri(ausgabe_nr) + '.tmp');
		Pakmaform.AltTopAusgabe := -1;
		neu := NIL;
		werkzeug := ed_zeiger;
		aendere_hauptmenue(id_menue_standard);

		pakmaform.topausgabe := -1;
		pakmaform.alttopausgabe := -1;
		pakmaform.ausgaben^.atdelete(ausgabe_nr);

		for fez := 0 to pakmaform.ausgaben^.Count - 1 do if tgedit(pakmaform.ausgaben^.items^[fez]).ausgabe_nr > ausgabe_nr then dec(tgedit(pakmaform.ausgaben^.items^[fez]).ausgabe_nr);
		for fez := 0 to pakmaform.ausgaben^.Count - 1 do if tgedit(pakmaform.ausgaben^.items^[fez]).rangfolge_nr > rangfolge_nr then dec(tgedit(pakmaform.ausgaben^.items^[fez]).rangfolge_nr);

		alt_closeall := closeall;
		closeall := True;
		updatemenu(False);
		closeall := alt_closeall;
		Ebenenform.Update;
	end;
	if animationselementeuebersichtform.showing then animationselementeuebersichtform.Update;
end;

procedure TGEdit.hintergrundbild_entfernen;
begin
	if bild_status <> id_bild_keines then bild_bitmap.Free;
end;

procedure TGEdit.loesche_zwischenspeicherbild(ncanvas: tcanvas; hintergrundbild: Boolean);
begin
	//	ncanvas.copymode:=whiteness;

	//	ncanvas.copyrect(rect(0,0,width,height),ncanvas,rect(0,0,width,height));
	//	ncanvas.copymode:=srccopy;

	ncanvas.brush.color := clwhite;
	ncanvas.pen.color := clwhite;
	ncanvas.rectangle(0, 0, Width, Height);
//	bitblt(ncanvas.Handle, 0,0,Width, Height, ncanvas.Handle, 0,0,whiteness);
	if hintergrundbild and (bild_status <> id_bild_keines) and (bild_status = id_bild_an) then {&SB55c: ge‰ndert}
		bitblt(ncanvas.Handle, bild_x, bild_y, bild_bitmap.Width, bild_bitmap.Height, bild_bitmap.canvas.handle, 0,0,srccopy);
	//	  ncanvas.draw(bild_x,bild_y,bild_bitmap);
{	else
begin
	ncanvas.copymode:=whiteness;
	ncanvas.copyrect(rect(0,0,ncanvas.width,ncanvas.height),ncanvas,rect(0,0,ncanvas.width,ncanvas.height));
	ncanvas.copymode:=srccopy;
end;}
end;

procedure TGEdit.zeichne_zwischenspeicher(zu, von: tcanvas);{&SB1: neu}
begin
	if not projekt_laedt_gerade then
	begin
		bitblt(zu.handle, 0,0,Width, Height, von.Handle, 0,0,srccopy);
		//		zu.copyrect(rect(0,0,width,height),von,rect(0,0,width,height));
	end;
end;

procedure TGEdit.zeichne_zwischenspeicher(zu, von: HDC);{&SB1: neu}
begin
	if not projekt_laedt_gerade then
	begin
		bitblt(zu, 0,0,Width, Height, von, 0,0,srccopy);
		//		zu.copyrect(rect(0,0,width,height),von,rect(0,0,width,height));
	end;
end;

procedure TGEdit.zeichne_zwischenspeicher_transparent(zu, von: HDC);{&SB1: neu}
begin
	if not projekt_laedt_gerade then
	begin
		TransparentBitBltEx(von, zu, Rect(0, 0, Width, Height), Rect(0, 0, Width, Height), clWhite);
	end;
end;

procedure TGEdit.zeichne_zwischenspeicher_transparent(zu, von: HDC; DrawRect: TRect);{&SB1: neu}
begin
	if not projekt_laedt_gerade then
	begin
		TransparentBitBltEx(von, zu, DrawRect, DrawRect, clWhite);
	end;
end;

procedure TGEdit.neu_zeichnen;
var
	scr: hdc;
	Zaehler: integer;
begin
	if not projekt_laedt_gerade then
  begin
		for Zaehler := 0 to Liste.Count - 1 do
		begin
			if PElement(Liste.Items[Zaehler]).Typ = ed_Schieber then PSchieber(Liste.Items[Zaehler]).S_Schieber.Visible := PEbene(Ebenen.Items[PSchieber(Liste.Items[Zaehler]).Ebene]).Daten.Sichtbar;
			if PElement(Liste.Items[Zaehler]).Typ = ed_skala then PSkala(Liste.Items[Zaehler]).BerechneSkala;
		end;
    mehrfachgezeichnet := False;{&CK27:neue Zeile}
    Paint_Akt_Schieber := NIL;{&CK27:neue Zeile}

    if not zwischenspeichern then
    {&SB35: neu}
    begin
      invalidaterect(handle, NIL, True);
      updatewindow(handle);
		end
    else redraw(True);
	end;
end;{}

procedure TGEdit.redraw(nauf_bildschirm: Boolean);{&SB1: neu}
var
  scr: hdc;
  info: tpaintstruct;
begin
  if not projekt_laedt_gerade then
  begin
    scr := getdc(handle);
    auf_bildschirm := nauf_bildschirm;
    paint;
    auf_bildschirm := True;
    releasedc(handle, scr);
  end;
end;

function TGEdit.GrafDatLaden;
var 
  isteingraph: pointer;
  ft: Longint;
var 
  suche: TSearchRec;
  sstr: array[0..255] of CHAR;
begin{GrafDatLaden}
	GrafDatLaden := 0;

	if liste^.Count <> 0 then
  begin
		ft := 0;
		isteingraph := NIL;
		repeat
      if PElement(liste^.items^[ft])^.typ = ed_graph then isteingraph := PElement(liste^.items^[ft]);
      inc(ft);
    until (isteingraph <> NIL) or (ft = liste^.Count);
  end
  else isteingraph := NIL;

  if IstEinGraph <> NIL then
  begin{es steht eine GraphDat-Datei zur Verf¸gung !}
    {Gibt es im temp. Verzeichnis schon eine Graphdat-Datei ?}
    strpcopy(sstr, GraphDat_File);
    if FindFirst(sstr, faAnyFile, suche) = 0 then
    begin
      if messagedlg({$ifdef usa}'Do You want to append the Diagramfile?'
        {$else}{$ifdef fra}'Voulez-vous y ajouter le fichier des graphes?'
        {$else}'Wollen Sie die Graphendatei anh‰ngen?'{$endif}{$endif},
        mtConfirmation, [mbYes, mbNo], 0) = id_yes then GrafDatLaden := 1;{Neue Daten anh‰ngen}
    end
    else GrafDatLaden := 2;{Es gibt keine alten Daten}
  end;
end;{GrafDatLaden}

procedure tgedit.zeichne_gitter(ncanvas: tcanvas);
var 
	x, y: Integer;
begin
  with ncanvas do
	begin
		pen.style := psSolid;
    pen.color := pakmaform.gitterfarbe;
    x := pakmaform.gitterursprungx;
    while x < clientwidth do
    begin
      MoveTo(x, 0);
      LineTo(x, clientheight - 1);
      inc(x, pakmaform.gitterweite);
    end;
    y := pakmaform.gitterursprungy;
    while y < clientheight do
    begin
      MoveTo(0,y);
			LineTo(clientwidth - 1,y);
      inc(y, pakmaform.gitterweite);
    end;
  end;
end;

procedure TGedit.Paint_move(alter_bereich: trect);{&SB1: neu}
var 
  scr: hdc;
	bereich: trect;
  fez: Longint;
	procedure zeichne(Teil: Pelement);
  begin
  	if not PEbene(Ebenen.Items[Teil.Ebene]).Daten.Sichtbar then exit; 
		if teil^.typ = ed_schieber then
		begin
      teil^.zeichnen(hintergrund_dc);
    end
    else
    begin
      setrect(bereich, teil^.startpos.x, teil^.startpos.y, teil^.endpos.x, teil^.endpos.y);
			if not (((teil^.markiert and (pakmaform.sperre_eingaben = sekeine)) or (teil^.typ <= ed_verschieben) or (teil^.typ = ed_ausgabe)) and
        rechtecke_ueberlappen(alter_bereich, bereich)) then if teil^.typ = ed_graph then
        begin
          pgrafenfenster(teil)^.update_chart(hintergrund_dc, False);{&SB52d: neu}

          teil^.zeichnen(hintergrund_dc);
          {  			teil^.zeichne_animation(hintergrund_dc);}
        end
        else teil^.zeichnen(hintergrund_dc);
		end;
	end;
begin
	scr := getdc(handle);
	if (bild_status <> id_bild_keines) and (bild_status = id_bild_an) then bitblt(hintergrund_dc, alter_bereich.left, alter_bereich.top,
			alter_bereich.right - alter_bereich.left - 1,alter_bereich.bottom - alter_bereich.top - 1,bild_dc,
			alter_bereich.left - bild_x, alter_bereich.top - bild_y, srccopy);
	if aendern_gr and aendern and pakmaform.gitteranzeigen and (pakmaform.gitterposition = gphinterallenelementen) then zeichne_gitter(hintergrund_canvas);
	for fez := 0 to liste^.Count - 1 do zeichne(liste^.items^[fez]);
	if aendern_gr and aendern and pakmaform.gitteranzeigen and (pakmaform.gitterposition = gpvorallenelementen) then zeichne_gitter(hintergrund_canvas);
	releasedc(handle, scr);
end;

procedure Tgedit.FormPaint(Sender: TObject);
var
	mssg: tmsg;
	f: Boolean;
	dc, scr: hdc;
	scr_altpal: thandle;
	zaehler: Longint;
	x, y: Integer;

	procedure zeichne_in_hintergrund(teil: pelement);
	begin
		if not PEbene(Ebenen.Items[Teil.Ebene]).Daten.Sichtbar then exit;
    if not (teil.typ in [ed_schieber, ed_graph]) then if teil.in_hintergrund_zeichnen and (teil.typ < ed_ausgabe) then
      begin
        if not nicht_paint then teil^.zeichnen(animations_dc)
			end;
  end;
  procedure zeichne(Teil: Pelement);
  begin
	  if not PEbene(Ebenen.Items[Teil.Ebene]).Daten.Sichtbar then exit;
    if teil^.typ = ed_schieber then
		{&SB1: neu}
		begin
      if (dc = animations_dc){and (hkern=0)} then
			begin
        {teil^.zeichnen(scr);}
{if dc=animations_dc then teil^.zeichne_knopf(hintergrund_dc,scr)
			else
			begin}
				teil^.zeichnen(animations_dc);
				{end;}
			end;
		end
		else if teil^.typ = ed_graph then
		begin
			teil^.zeichnen(animations_dc);
			pgrafenfenster(teil)^.update_chart(animations_dc, False);
			(*			teil^.zeichne_animation(dc); {Graph!!!}*)
		end
		else if not (teil.in_hintergrund_zeichnen and (teil.typ < ed_ausgabe)) then if not (teil^.Stempeln and stempel_ein_glob) then teil^.zeichnen(animations_dc)
			else if not nicht_paint then teil^.zeichnen(animations_dc)
			else teil^.zeichnen(animations_dc);{&SB1: richtigen Zwischenspeicher w‰hlen}
	end;
	procedure zeichne_schnell(teil: pelement);
	begin
		if not PEbene(Ebenen.Items[Teil.Ebene]).Daten.Sichtbar then exit;
		if aendern then Teil^.zeichnen(DC)
		else
		begin
			if (teil^.typ > ed_ausgabe) or teil.in_hintergrund_zeichnen then teil^.zeichnen(DC)
			else {teil^.zeichne_animation(DC);} teil^.zeichnen(DC);{%PK ge‰ndert}
		end;
		if teil^.typ = ed_graph then pgrafenfenster(teil)^.update_chart(dc, False);
	end;

	procedure Loesche_GraphenHintergrund(Teil: PElement);
	begin
		if not PEbene(Ebenen.Items[Teil.Ebene]).Daten.Sichtbar then exit;
		if Teil.Typ = ed_Graph then
		begin
			if zwischenspeichern then
			begin
				if (bild_status <> id_bild_keines) and (bild_status = id_bild_an) then
					bitblt(Hintergrund_DC, Teil.startpos.x - 5, Teil.startpos.y, Teil.endpos.x - Teil.startpos.x + 10, Teil.endpos.y - Teil.startpos.y + 15, bild_bitmap.canvas.handle, Teil.startpos.x,Teil.startpos.y,srccopy)
				else bitblt(Hintergrund_DC, Teil.startpos.x - 5, Teil.startpos.y, Teil.endpos.x - Teil.startpos.x + 10, Teil.endpos.y - Teil.startpos.y + 15, Hintergrund_DC, Teil.startpos.x,Teil.startpos.y,whiteness);
				PGrafenFenster(Teil).First := True;
				PGrafenFenster(Teil).GetVarData;
				PGrafenFenster(Teil).Zeichnen(Hintergrund_DC);
			end
			else
			begin
				bitblt(scr, Teil.startpos.x - 5, Teil.startpos.y, Teil.endpos.x - Teil.startpos.x + 10, Teil.endpos.y - Teil.startpos.y + 15, scr, Teil.startpos.x,Teil.startpos.y,whiteness);
				PGrafenFenster(Teil).First := True;
				PGrafenFenster(Teil).GetVarData;
				PGrafenFenster(Teil).Zeichnen(scr);
			end;
		end;
	end;

begin
{Paint}
{&CK8a: Der Aufruf von GetVariabData an den Stellen &CK8b/c mÅ·te meiner
				Meinung nach vîllig ausreichen. Der Aufruf an dieser Stelle bedeutet
				immerhin einen Aufruf nach jedem Ausgabe-Befehl des Kernprogramms,
				wirkt also sicherlich programmverlangsamend . Hat dazu noch irgend-
				jemand eine Meinung?}
	{GetVariabData; }

	if not projekt_laedt_gerade then
	{&SB47: neu}
	begin
		dc := getdc(handle);
		scr := dc;

		if zwischenspeichern then
		{&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
		begin
			if nicht_paint then
			begin
				if Paint_Akt_Schieber <> NIL then
				begin{&CK20:neue IF-Struktur}
					{IF Paint_Akt_Schieber^.FParent = @Self THEN Paint_Akt_Schieber^.Zeichnen(dc);}
					{&CK25a: AusfÅhrung bedingt} {&SB1: ausgeklammert}
					if peekmessage(mssg, 0, wm_Paint, WM_Paint, pm_noRemove) then EXIT;{&CK25b:neue Zeile}
					Paint_Akt_Schieber := NIL;
					exit;
				end;
			end;
			setbkmode(scr, transparent);
			dc := hintergrund_dc;
			setbkmode(dc, transparent);

			if not nicht_paint and aendern_gr then loesche_zwischenspeicherbild(hintergrund_canvas, True)
			else if BereichsgrenzenGeaendert then
			begin
				BereichsgrenzenGeaendert := False;
				Force_Update_Chart := True;
//				for zaehler := 0 to liste^.Count - 1 do Loesche_GraphenHintergrund(liste^.items^[zaehler]);
			end;
			{&SB52a: ge‰ndert}

			if aendern_gr and aendern and pakmaform.gitteranzeigen and (pakmaform.gitterposition = gphinterallenelementen) then zeichne_gitter(hintergrund_canvas);

			for zaehler := 0 to liste^.Count - 1 do zeichne(liste^.items^[zaehler]);

			zeichne_zwischenspeicher(animations_DC, hintergrund_DC);{&SB1: Hintergrundspeicher in Animationsspeicher kopieren}
			ZeichneVideos(False);

			dc := animations_dc;
			setbkmode(dc, transparent);
			for zaehler := 0 to liste^.Count - 1 do zeichne_in_hintergrund(liste^.items^[zaehler]);
			for zaehler := 0 to liste^.Count - 1 do zeichne(liste^.items^[zaehler]);
			if eigenschaftenform.showing then eigenschaftenform.ausgabefenster_paint(dc);

			if Abs_Nullpunkt_Justieren then Animations_Canvas.Draw(Abs_Nullpunkt.X - 3, Abs_Nullpunkt.Y - 3, abs_nullpunkt_bewegen_bmp);

			if aendern_gr and aendern and pakmaform.gitteranzeigen and (pakmaform.gitterposition = gpvorallenelementen) then zeichne_gitter(animations_canvas);

			if auf_bildschirm then zeichne_zwischenspeicher(scr, animations_dc);{&SB1: Animationsspeicher auf Bildschirm kopieren}
			SelectObject(scr, scr_altpal);
			{nicht_paint:=false;}
		end
		else
		begin
			if Paint_Akt_Schieber <> NIL then
			begin{&CK20:neue IF-Struktur}
				if Paint_Akt_Schieber^.FParent = @Self then Paint_Akt_Schieber^.Zeichne_Text(DC);{&CK25a: AusfÅhrung bedingt}
				if peekmessage(mssg, 0, wm_Paint, WM_Paint, pm_noRemove) then EXIT;{&CK25b:neue Zeile}
				Paint_Akt_Schieber := NIL;
				exit;
			end;

			if not mehrfachgezeichnet then {&CK17: AusfÅhrung nur noch bedingt}
        if maxwin = NIL then for zaehler := 0 to liste^.Count - 1 do zeichne_schnell(liste^.items^[zaehler])
        else if PEbene(Ebenen.Items[MaxWin.Ebene]).Daten.Sichtbar then MaxWin^.Zeichnen(DC);
			if eigenschaftenform.showing then eigenschaftenform.ausgabefenster_paint(dc);
    end;
    releasedc(handle, scr);
  end;
end;

procedure Tgedit.FormMouseDown(Sender: TObject; Button: TMouseButton;
	Shift: TShiftState; X, Y: Integer);
var
	rect: Trect;
	dc, scr: hdc;
	Bereich: TRect;
	AMenu: HMenu;
	info: tpaintstruct;
	ft: Longint;
	newpoint: tpoint;
	fez: Longint;
	function teste_position(Teil: Pelement): Boolean;
	begin
		if not PEbene(Ebenen.Items[Teil.Ebene]).Daten.Sichtbar then
		begin
			teste_position := false;
			exit;
		end;
		if zwischenspeichern then
		{&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
    begin
      scr := GetDC(handle);{&SB1: In Animationsspeicher malen}
			dc := animations_dc;
    end
    else dc := getdc(handle);

    teste_position := False;
    if aendern then teste_position := (255 > teil^.punkt_innerhalb(DC, Position_1))
    else if teil^.typ > ed_ausgabe then teste_position := (255 > teil^.punkt_innerhalb(DC, Position_1));

    if zwischenspeichern then
    {&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
		begin
			(*					zeichne_zwischenspeicher(scr,animations_dc); {&SB1: Animationsspeicher auf Bildschirm kopieren}*)
			releaseDC(handle, scr)
		end
		else releasedc(handle, dc);
	end;
begin
	if Abs_Nullpunkt_Gewaehlt then exit;
	if not pakmaform.entwicklungsmodus or (hkern <> 0) then exit;
	Position_1.x := x;
	Position_1.y := y;
	if ignoreclick then ignoreclick := False
	else
	begin
		Shift_gedrueckt := (ssShift in shift) and (Pakmaform.Sperre_Eingaben = seKeine);
		Strg_gedrueckt := (ssCtrl in shift) and (Pakmaform.Sperre_Eingaben = seKeine);
		if (button = mbleft) and not (ssdouble in shift) then
		begin{ Linke Maustaste gedr¸ckt }
			erste_bewegung := True;
			getwindowrect(Handle, Rect);
{with rect do begin
		 inc(left,4);
		 dec(right,4);
		 dec(bottom,4);
		 inc(top,42+s_hoehe+6);
	 end;}
			if pakmaform.sperre_eingaben = sekeine then clipcursor(@Rect);
			if aendern_gr or not glob_changed then
			{CK7: 'or not glob_changed' ist neu} {&CK26g: entspricht neuem Typ}
			begin{aendern erlaubt}
				glob_changed := True;
				if werkzeug = ed_grafwaehlen then GrafPruefen;
				if werkzeug = ed_nullpunkt then nullpunkt_ist_gewaehlt;

				case werkzeug of
					ed_zlinie: neu := New(PZlinie, Init(Position_1, position_1, linienfarbe, fuellfarbe, True, self));
					ed_zrechteck: neu := New(PZRechteck, Init(Position_1, position_1, linienfarbe, fuellfarbe, True, self));
					ed_vektor: neu := New(PVektor, Init(Position_1, position_1, linienfarbe, fuellfarbe, True, self));
					ed_feder: neu := New(PFeder, Init(Position_1, position_1, linienfarbe, fuellfarbe, True, self));
					ed_Widerstandkette: neu := New(PWiderstandkette, Init(Position_1, position_1, linienfarbe, fuellfarbe, True, self));
					ed_kreis: neu := New(PKreis, Init(Position_1, position_1, linienfarbe, fuellfarbe, True, self));
					ed_uhr: neu := New(PUhr, Init(Position_1, position_1, linienfarbe, fuellfarbe, True, self));
					ed_text: neu := New(Ptext, Init(Position_1, position_1, linienfarbe, fuellfarbe, True, self));
					ed_skala: neu := New(PSkala, Init(Position_1, position_1, linienfarbe, fuellfarbe, True, self));
					ed_bitmap: neu := New(PBitmapx, Init(Position_1, Position_1, linienfarbe, fuellfarbe, True, self));
					ed_pfeil: neu := New(PPfeil, Init(Position_1, position_1, linienfarbe, fuellfarbe, True, self));
					ed_pfeilNeu: neu := New(PPfeilNeu, Init(Position_1, position_1, linienfarbe, fuellfarbe, True, self));

					{%Pk2:}
					ed_vektor_Reihe: neu := New(PVektor_Reihe, Init(Position_1, position_1, linienfarbe, fuellfarbe, True, self));

					ed_benutzer_bitmap: neu := New(Pbenutzer_Bitmap, Init(Position_1, Position_1, linienfarbe, fuellfarbe, True, self));
					{&SB19: neu}
					ed_dreieck: neu := New(Pdreieck, Init(Position_1, position_1, linienfarbe, fuellfarbe, True, self));
					ed_video: neu := New(Pvideo, Init(Position_1, position_1, linienfarbe, fuellfarbe, True, self));

					{&20} { Hier weitere Elemente erg‰nzen !! }

					else knopf_unten;
				end;
				if (neu <> NIL) and (werkzeug in [ed_zlinie..ed_benutzer_bitmap]) then
				begin
					pelement(neu).liniendicke := liniendicke;
					pelement(neu).linienmuster := linienmuster;
				end;
				if werkzeug > ed_verschieben then
				begin
					altes_werkzeug := werkzeug;
					werkzeug := ed_einfuegen;
					loesche_markierungen;
				end;
			end
			{aendern erlaubt}
			else knopf_unten;

			{&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
		end;{ Linke Maustaste gedr¸ckt }
		if (button = mbright) and (pakmaform.sperre_eingaben = sekeine) then
		begin{WMRButtonDown}

			SetFocus;{&SB8: neu}

			if not aendern_gr then
			begin
				//		 optionen_diag;

				exit;{CK26m: neue Zeile erweitert Editiersperre}
			end;
			Position_1.x := x;
			Position_1.y := y;

			if not shift_gedrueckt or (Pakmaform.Sperre_Eingaben <> seKeine) then loesche_markierungen;

			if liste^.Count <> 0 then
			begin
				if not (Strg_gedrueckt and (Neu <> nil) and teste_position(neu)) then
				begin
					ft := liste^.Count - 1;
					neu := NIL;
					repeat
						if teste_position(liste^.items^[ft]) then	neu := liste^.items^[ft];
						dec(ft);
					until (neu <> NIL) or (ft = -1);
				end;
			end
			else neu := NIL;
			if Neu <> NIL then
			begin
(*        Pakmaform.AktiveEbene := Neu.Ebene;
				Pakmaform.SetzeTitel;
				Ebenenform.Update;*)
			end
			else loesche_markierungen;

			if zwischenspeichern then redraw(True);{&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
			if neu <> NIL then
			{wenn ja }
			begin
				newpoint := clienttoscreen(point(x, y));
				popelemente.popup(newpoint.x, newpoint.y);
			end

			else optionen_diag;
		end;
	end;
	if animationselementeuebersichtform.showing then animationselementeuebersichtform.selectelement;
	Pakmaform.AusschneidenFenster := nil;
	if Pakmaform.VerschiebenListe <> nil then Dispose(Pakmaform.VerschiebenListe, Done);
	Pakmaform.VerschiebenListe := nil;
end;

procedure TGEdit.Nullpunkt_ist_gewaehlt;
begin
	neu^.Nullpunkt_ist_gewaehlt(position_1, position_1);
	ClipCursor(nil);
	screen.cursor := crdefault;
	if pakmaform.sperre_eingaben = seabsnullpunkt then Abs_Nullpunkt_Gewaehlt := True
	else Werkzeug := ed_zeiger;
	Abs_Nullpunkt := Position_1;
	neu_zeichnen;
	updatewindow(handle);
end;

procedure TGedit.Nullpunkt_loeschen;
begin
  if neu^.s_markiert then
  begin
		neu^.s_s.st.null_noch_setzen := True;
    neu^.s_s.st.ref_index := -1;
    neu^.s_s.st.null.x := neu^.startpos.x;
    neu^.s_s.st.null.y := neu^.startpos.y;
  end;
  if neu^.e_markiert then
  begin
    neu^.e_s.st.null_noch_setzen := True;
    neu^.e_s.st.ref_index := -1;
    neu^.e_s.st.null.x := neu^.endpos.x;
    neu^.e_s.st.null.y := neu^.endpos.y;
  end;
  neu_zeichnen;
  updatewindow(handle);
  updatemenu(False);
end;

procedure TGEdit.GrafPruefen;
var 
  fund: PElement;
  DC, scr: HDC;
	ft: Longint;
begin{GrafPruefen}
  if liste^.Count <> 0 then
  begin
    fund := NIL;
    ft := 0;
		repeat
			if zwischenspeichern then
      {&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
      begin
        scr := GetDC(handle);{&SB1: In Animationsspeicher malen}
        dc := animations_dc;
      end
			else dc := getdc(handle);

      if pelement(liste^.items^[ft])^.typ = ed_graph then
      begin
        if 255 > pelement(liste^.items^[ft])^.punkt_innerhalb(DC, Position_1) then fund := pelement(liste^.items^[ft])
        else fund := NIL;
      end 
      else fund := NIL;

      if zwischenspeichern then
      {&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
      begin
        (*					zeichne_zwischenspeicher(scr,dc); {&SB1: Animationsspeicher auf Bildschirm kopieren}*)
        releaseDC(handle, scr);
      end
			else releasedc(handle, dc);

      inc(ft);
    until (fund <> NIL) or (ft = liste^.Count);
	end
  else fund := NIL;
  if fund <> NIL then
	begin
    fensterzeiger^ := liste^.indexof(fund);
		setstatusline({$ifdef usa}'Diagram is linked'{$else}
			{$ifdef fra}'Relation avec graphe Ètablie'{$else}
			'Verbindung zu Graph hergestellt.'{$endif}{$endif});
		werkzeug := ed_zeiger;
	end
	else
	begin
		setstatusline({$ifdef usa}'Attention: Please click Diagram'{$else}
			{$ifdef fra}'Attention: Cliquer sur graphe SVP'{$else}'Achtung: Bitte Graph anklicken !'{$endif}{$endif});
		messagebeep(0);
	end;
end;{GrafPruefen}

procedure TGEdit.Knopf_unten;
var
	AltNeu: PElement;
	DC, scr: HDC;
	art: TOperation;
	ft: Longint;
	fez: Longint;
	function inmarke(teil: pelement): Boolean;
	begin
		if not PEbene(Ebenen.Items[Teil.Ebene]).Daten.Sichtbar then
		begin
			inmarke := false;
			exit;
		end;
		if aendern then inmarke := teil^.in_marke(Position_1, zieh_pos, art, vers)
		else if teil^.typ > ed_ausgabe then inmarke := teil^.in_marke(Position_1, zieh_pos, art, vers)
		else inmarke := False;
	end;
	procedure zeichne(Teil: PElement);
	begin
		if not PEbene(Ebenen.Items[Teil.Ebene]).Daten.Sichtbar then exit;
	end;
	function teste_position(Teil: Pelement): Boolean;
	begin
		if not PEbene(Ebenen.Items[Teil.Ebene]).Daten.Sichtbar then
		begin
			teste_position := false;
			exit;
		end;
		if zwischenspeichern then
		{&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
		begin
			scr := GetDC(handle);{&SB1: In Animationspeicher malen}
			dc := animations_dc;
		end
		else dc := getdc(handle);

		if aendern then teste_position := (255 > teil^.punkt_innerhalb(DC, Position_1))
		else
		begin
			if teil^.typ > ed_ausgabe then
			begin
				teste_position := (255 > teil^.punkt_innerhalb(DC, Position_1));
			end
			else
			begin
				teste_position := False;
			end;
		end;

		if zwischenspeichern then
		{&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
		begin
			(* 					zeichne_zwischenspeicher(scr,animations_dc); {&SB1: Animationsspeicher auf Bildschirm kopieren}*)
			releaseDC(handle, scr);
		end
		else releasedc(handle, dc);
	end;
begin{Knopf_unten}
	if not aendern_gr then
	begin
		neu_zeichnen;
		exit;
	end;
(*	 if zwischenspeichern then {&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
	 begin
	 redraw(true);
	 exit;
	 end
	 else exit; {&CK26j: Editiersperre erweitert}*)
	AltNeu := Neu;
	if (werkzeug <> ed_nullpunkt) and (werkzeug <> ed_rel_nullpunkt) then if liste^.Count <> 0 then
		begin
			ft := 0;
			neu := NIL;
			repeat
				if inmarke(pelement(liste^.items^[ft])) then neu := pelement(liste^.items^[ft]);
				inc(ft);
			until (neu <> NIL) or (ft = liste^.Count);
			if (neu <> nil) then AltNeu := Neu;
(*      if Neu <> NIL then
			begin
				Pakmaform.AktiveEbene := Neu.Ebene;
				Pakmaform.SetzeTitel;
				Ebenenform.Update;
			end;*)
		end
		else neu := NIL;
	if neu <> NIL then
	{wenn ja }
	begin{Ziehen}
		for fez := 0 to liste^.Count - 1 do inmarke(liste^.items^[fez]);{auch darunterliegende Objekte markieren}
		if werkzeug <> ed_nullpunkt then case art of
			all: werkzeug := ed_ziehen;{schalte auf Objekt ziehen um }
			ver: werkzeug := ed_ziehen_ver;{Nur vertikal !}
			hor: werkzeug := ed_ziehen_hor;{Nur horizontal !}
			aro: werkzeug := ed_ziehen_aro;
			alu: werkzeug := ed_ziehen_alu;
		end;
		updatemenu(True);
		if neu^.typ < ed_ausgabe then if not zwischenspeichern then
			{&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
			begin
				invalidaterect(handle, NIL, True);
				updatewindow(handle);
			end;
	end
	{Ziehen}
	else
	begin{Objektauswahl } {Jetzt kann nur noch Objektauswahl vorliegen }
		if not (shift_gedrueckt) then loesche_markierungen;{ wenn nˆtig alle Markierungen lˆschen }
		{ Die Objekte werden jetzt r¸ckw‰rts ¸berpr¸ft }

		if liste^.Count <> 0 then
		begin
			if Strg_gedrueckt and (AltNeu <> nil) and teste_position(AltNeu) then
			begin
				if not Shift_gedrueckt then AltNeu.Markiert_false;
				ft := liste^.IndexOf(AltNeu) - 1;
				neu := NIL;
				repeat
					if ft = -1 then ft := Liste.Count - 1;
					if teste_position(liste^.items^[ft]) then	neu := liste^.items^[ft];
					dec(ft);
				until neu <> NIL;
			end
			else
			begin
				ft := liste^.Count - 1;
				neu := NIL;
				repeat
					if teste_position(liste^.items^[ft]) then	neu := liste^.items^[ft];
					dec(ft);
				until (neu <> NIL) or (ft = -1);
			end;
			if Neu <> NIL then
			begin
//        Pakmaform.AktiveEbene := Neu.Ebene;
				if Ebenenform.bGesamteEbeneMarkieren.Down and (Pakmaform.Sperre_Eingaben = seKeine) then for ft := 0 to Liste.Count - 1 do if (PElement(Liste.Items[ft]).Ebene = Neu.Ebene) and (Aendern or (PElement(Liste.Items[ft]).Typ > ed_Ausgabe)) then PElement(Liste.Items[ft]).Markiert := True;
(*        Pakmaform.SetzeTitel;
				Ebenenform.Update;*)
			end;
		end
		else neu := NIL;

		if neu <> NIL then
		{wenn ja }
		begin
			werkzeug := ed_verschieben;{schalte auf Objekt verschieben }
			updatemenu(True);
		end
		else
		begin
			if aendern then
			begin
				werkzeug := ed_gummiband;{sonst schalte auf Auswahl ¸ber Gummiband }
				alte_pos_2 := position_1;
			end;
		end;
	end;{Objektauswahl }
end;{Knopf_unten}

procedure TGEdit.Loesche_markierungen;
var 
  DC, scr: HDC;
  fez: Longint;
	procedure killmarker(Teil: PElement);
  begin
		if not PEbene(Ebenen.Items[Teil.Ebene]).Daten.Sichtbar then exit;
		if teil^.markiert then
		begin
      if not zwischenspeichern then teil^.loesche_marken(DC);{&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}

{           Teil^.markiert := false;
					 Teil^.s_markiert := false;
					 teil^.e_markiert := false;}
{Neue Procedure in TElement angelegt,welche die hier eben auskommentierten Zeilen
					 ausf¸hrt, jedoch noch Erg‰nzungen in geerbten Elemneten zul‰ﬂt. }
      teil^.markiert_false;

      if not zwischenspeichern then {&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
        if teil^.typ < ed_grossanzeige then {Es handelt sich um Animationsobjekt}
          teil^.zeichnen(DC);
    end;
  end;
begin{Loesche_markierungen }
  if zwischenspeichern then
  {&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
  begin
    scr := Getdc(handle);{&SB1: In Animationsspeicher malen}
    dc := animations_dc;
  end
  else dc := getdc(handle);

  for fez := 0 to liste^.Count - 1 do killmarker(liste^.items^[fez]);

  if zwischenspeichern then
	{&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
	begin
		neu_zeichnen;
    releaseDC(handle, scr);
  end
  else releasedc(handle, dc);
	updatemenu(True);
{  invalidaterect(handle,nil,false);
	updatewindow(handle);}
end;{Loesche_markierungen }

procedure Tgedit.FormResize(Sender: TObject);
var 
  dc: hdc;
  info: tpaintstruct;
  menu: hmenu;
  Enabled: Word;
begin
	menu := getmenu(pakmaform.handle);{&SB8: neu}
	if (bild_status <> id_bild_keines) and fileexists(td + '\bild' + stri(ausgabe_nr) + '.tmp') then pakmaform.mhintergrundbildexportieren.Enabled := True
	else pakmaform.mhintergrundbildexportieren.Enabled := False;

(*	width:=loword(msg.lparam);
	attr.h:=hiword(msg.lparam);
	case msg.wparam of
		size_maximized: fenster_status:=sw_showmaximized;
		size_minimized: fenster_status:=sw_showminimized;
		size_restored: fenster_status:=sw_restore;
	end;
	if (msg.wparam=size_minimized) or ((msg.wparam=size_restored) and (attr.h=0)) then nicht_aktualisieren:=true
		 else nicht_aktualisieren:=false;*)
(*	if (windowstate=wsminimized) then nicht_aktualisieren:=true
		 else nicht_aktualisieren:=false;*)
	if (oldwidth <> clientwidth) or (oldheight <> clientheight) then if zwischenspeichern then
		{&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
		begin
			{		nicht_paint:=false;}

			selectObject(Animations_DC, Animations_AltBitmap);
			DeleteObject(Animations_Bitmap);
			{		deleteDC(Animations_DC);}
(*		selectObject(Hintergrund_DC,Hintergrund_AltBitmap);
		DeleteObject(Hintergrund_Bitmap);
		deleteDC(Hintergrund_DC);*)
			dc := getdc(handle);
			Animations_Bitmap := createcompatiblebitmap(dc, Width, Height);
			{		Animations_DC:=CreateCompatibleDC(DC);}
			Animations_AltBitmap := SelectObject(Animations_DC, Animations_Bitmap);
			setbkmode(animations_dc, transparent);
			loesche_zwischenspeicherbild(animations_canvas, True);

(*		Hintergrund_Bitmap:=createcompatiblebitmap(dc,attr.w,attr.h);
		Hintergrund_DC:=CreateCompatibleDC(DC);
		Hintergrund_AltBitmap:= SelectObject(Hintergrund_DC,Hintergrund_Bitmap);*)
			setbkmode(hintergrund_dc, transparent);
			paint;
			releasedc(handle, dc);
		end;
	oldwidth := clientwidth;
	oldheight := clientheight;
end;

procedure TGEdit.aendern_status;
var
	scr: hdc;
	info: tpaintstruct;
begin
  nicht_paint := False;
  aendern := True;
  if not pakmaform.gerade_geladen then
  begin
    resetpos;
    paint;
  end;
  pakmaform.gerade_geladen := False;
	pakmaform.updatemenuitems(self);
end;

procedure Tgedit.FormMouseMove(Sender: TObject; Shift: TShiftState; X,
  Y: Integer);
const 
	minsize = 17;
var
	temppointer: pelement;
	ft: Longint;
	DC, scr: HDC;
	alterwert,
	alterwert2,
	dely, delx,
	dx, dy, Zaehler: Integer;
	alter_bereich,
	neuer_bereich,
	uebermalt: Trect;
	art: TOperation;
	neutemp: PElement;
	altCursor: HCursor;{&CK22a:neue Variable}
	p1, p2: tpoint;
	links, oben: Integer;{&SB1: neu}
	fez, pfeilNeuLaenge: Longint;
  procedure schieben(Teil: PELement);
  var 
    pz: Longint;
  begin
		if not PEbene(Ebenen.Items[Teil.Ebene]).Daten.Sichtbar then exit;
    if not zwischenspeichern and (teil^.typ <> ed_vektor_reihe) then teil^.verschiebe(DC, dx, dy, Position_1, Position_2)
      {&SB72: ge‰ndert}
		else if teil^.markiert then
    begin
      if (teil^.typ in [ed_grossanzeige..ed_balken]) or
				(not zwischenspeichern and (teil^.typ = ed_vektor_reihe)) then teil^.loeschen_v(dc);{&SB72: ge‰ndert}
			teil^.startpos.x := teil^.startpos.x + dx;
      teil^.startpos.y := teil^.startpos.y + dy;
      teil^.endpos.x := teil^.endpos.x + dx;
      teil^.endpos.y := teil^.endpos.y + dy;
      if teil^.s_nullpunkt.markiert then
      begin
        teil^.s_s^.st.null.x := teil^.s_s^.st.null.x + dx;
        teil^.s_s^.st.null.y := teil^.s_s^.st.null.y + dy;
      end;
      if teil^.e_nullpunkt.markiert then
      begin
        teil^.e_s^.st.null.x := teil^.e_s^.st.null.x + dx;
        teil^.e_s^.st.null.y := teil^.e_s^.st.null.y + dy;
      end;
      if teil^.typ = ed_vektor_reihe then with pvektor_reihe(teil)^ do
        begin
          reihe_endpos.x := reihe_endpos.x + dx;
          reihe_endpos.y := reihe_endpos.y + dy;
          for pz := 0 to reihe^.Count - 1 do pelt_item(reihe^.at(pz))^.Verschiebe_Item(DC, dx, dy);
        end;
      if teil^.typ in [ed_grossanzeige..ed_balken] then teil^.zeichnen_v(dc);
    end;
	end;
	procedure bereich_testen(Teil: PElement);
	var
    O_bereich: Trect;
  begin
		if not PEbene(Ebenen.Items[Teil.Ebene]).Daten.Sichtbar then exit;
    if teil^.markiert then
    begin
      teil^.beleg_bereich(o_bereich);
      grossbereich(o_bereich, alter_bereich, alter_bereich);
    end;
	end;
  function inmarke(Teil: PElement): Boolean;
  begin
		if not PEbene(Ebenen.Items[Teil.Ebene]).Daten.Sichtbar then
    begin
    	inmarke := false;
    	exit;
    end;
    inmarke := Teil^.in_marke(Position_2, zieh_pos, art, vers);
  end;
  function teste_position(Teil: Pelement): Boolean;
	begin
		if not PEbene(Ebenen.Items[Teil.Ebene]).Daten.Sichtbar then
    begin
    	teste_position := false;
    	exit;
    end;
    if zwischenspeichern then
    {&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
		begin
      scr := GetDC(handle);{&SB1: In Animationsspeicher malen}
      dc := hintergrund_dc;
    end
    else dc := getdc(handle);

    teste_position := (255 > teil^.punkt_innerhalb(DC, Position_2));

    if zwischenspeichern then
    {&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
    begin
      (*					zeichne_zwischenspeicher(scr,animations_dc); {&SB1: Animationsspeicher auf Bildschirm kopieren}*) {!!!}
      releaseDC(handle, scr);
    end
		else releasedc(handle, dc);
	end;
	function IstAusgabe(Teil: PElement): Boolean;
  begin
		if not PEbene(Ebenen.Items[Teil.Ebene]).Daten.Sichtbar then
    begin
    	IstAusgabe := False;
    	exit;
    end;
    IstAusgabe := False;
    if Teil^.markiert and (Teil^.typ < ed_Ausgabe) then IstAusgabe := True;
  end;
begin{mousemove}
	if Abs_Nullpunkt_Gewaehlt then exit;
	if not pakmaform.entwicklungsmodus or not aendern_gr or (pakmaform.sperre_eingaben <> sekeine) or (hkern <> 0) then exit;{CK26n: neue Zeile erweitert Editiersperre}
	Position_2.x := x;
	Position_2.y := y;
  dely := 0;
  delx := 0;
  if (werkzeug > ed_zeiger) and (werkzeug <= ed_verschieben) then
  begin{anderes Werkzeug aktiv }
    Objekt_wurde_verschoben := True;
		if zwischenspeichern then
    {&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
    begin
      scr := GetDC(handle);{&SB1: In Animationsspeicher malen}
      dc := hintergrund_dc;
    end
    else dc := getdc(handle);

{Zun‰chst wird das Rechteck bestimmt, den das Objekt vor der Bewegung
	 ¸berlagert :}
    if (werkzeug = ed_gummiband) then
		begin
			rechteck(position_1.x, position_1.y, alte_pos_2.x, alte_pos_2.y, alter_bereich);
		end
		else if (werkzeug <> ed_nullpunkt) and (Neu <> NIL) and (Pakmaform.Sperre_Eingaben = seKeine) then
		begin
			rechteck(neu^.startpos.x, neu^.startpos.y, neu^.endpos.x, neu^.endpos.y, alter_bereich);
			if (neu^.typ = ed_vektor) or (neu^.typ = ed_vektor_Reihe){%PK2} then dely := 5;
			for fez := 0 to liste^.Count - 1 do bereich_testen(liste^.items^[fez]);
		end;
		{Dieses Rechteck muﬂ um die Grˆﬂe der Markierungen erweitert werden: }

		alter_bereich.left := alter_bereich.left - mh - delx - 1;
		alter_bereich.right := alter_bereich.right + mh + delx + 1;
		alter_bereich.top := alter_bereich.top - mh - dely - 1;
		alter_bereich.bottom := alter_bereich.bottom + mh + dely + 2;
		if not erste_bewegung or (werkzeug = ed_gummiband) then case werkzeug of {&SB1: ge‰ndert}
				ed_einfuegen:
				begin
					if not zwischenspeichern then neu^.loeschen(DC);{&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}

					if (neu^.typ = ed_uhr) or (neu^.typ = ed_kreis) then
					{&SB1: ge‰ndert}
					begin
						alter_bereich.left := neu^.startpos.x - maximum(10,round(neu^.radius * sqrt(2)));
						alter_bereich.right := neu^.startpos.x + maximum(10,round(neu^.radius * sqrt(2)));
						alter_bereich.top := neu^.startpos.y - maximum(10,round(neu^.radius * sqrt(2)));
						alter_bereich.bottom := neu^.startpos.y + maximum(10,round(neu^.radius * sqrt(2)));

						neu^.radius := round(abstand_p_p(neu^.startpos, position_2));
					end;

					if neu^.typ = ed_feder then
					{&SB1: neu}
					begin
						alter_bereich.left := alter_bereich.left - pfeder(neu)^.breite;
						alter_bereich.right := alter_bereich.right + pfeder(neu)^.breite;
						alter_bereich.top := alter_bereich.top - pfeder(neu)^.breite;
						alter_bereich.bottom := alter_bereich.bottom + pfeder(neu)^.breite;
					end;

					if neu^.typ = ed_pfeil then
					{&SB1: neu}
					begin
						alter_bereich.left := alter_bereich.left - round(ppfeil(neu)^.laenge);
						alter_bereich.right := alter_bereich.right + round(ppfeil(neu)^.laenge);
						alter_bereich.top := alter_bereich.top - round(ppfeil(neu)^.laenge);
						alter_bereich.bottom := alter_bereich.bottom + round(ppfeil(neu)^.laenge);
					end;

					if neu^.typ = ed_pfeilNeu then
					{&SB1: neu}
					begin
						if not ppfeilNeu(neu)^.FesteLaenge then pfeilNeuLaenge := round(sqrt(sqr(ppfeilNeu(neu)^.startpos.x - ppfeilNeu(neu)^.endpos.x) + sqr(ppfeilNeu(neu)^.startpos.y - ppfeilNeu(neu)^.endpos.y)))
						else pfeilNeuLaenge := round(ppfeilNeu(neu)^.laenge);
						alter_bereich.left := alter_bereich.left - pfeilNeuLaenge;
						alter_bereich.right := alter_bereich.right + pfeilNeuLaenge;
						alter_bereich.top := alter_bereich.top - pfeilNeuLaenge;
						alter_bereich.bottom := alter_bereich.bottom + pfeilNeuLaenge;
					end;

					if neu^.typ = ed_vektor then
					{&SB1: neu}
					begin
						alter_bereich.left := alter_bereich.left - 5;
						alter_bereich.right := alter_bereich.right + 5;
						alter_bereich.top := alter_bereich.top - 5;
						alter_bereich.bottom := alter_bereich.bottom + 5;
					end;

					if neu^.typ = ed_widerstandkette then
					{&SB1: neu}
					begin
						alter_bereich.left := alter_bereich.left - pwiderstandkette(neu)^.w_breite;
						alter_bereich.right := alter_bereich.right + pwiderstandkette(neu)^.w_breite;
            alter_bereich.top := alter_bereich.top - pwiderstandkette(neu)^.w_breite;
						alter_bereich.bottom := alter_bereich.bottom + pwiderstandkette(neu)^.w_breite;
					end;

          if neu^.typ = ed_vektor_reihe then
          {&SB72: neu}
          begin
            alter_bereich.left := minimum(neu^.startpos.x, neu^.endpos.x) - 3 * xabstand - maximum(10, - pvektor_reihe(neu)^.xoffset);
            alter_bereich.right := maximum(neu^.startpos.x, neu^.endpos.x) + 3 * xabstand + maximum(10,pvektor_reihe(neu)^.xoffset + pvektor_reihe(neu)^.bild_breite);
            alter_bereich.top := minimum(neu^.startpos.y, neu^.endpos.y) - 3 * yabstand - maximum(10, - pvektor_reihe(neu)^.yoffset);
            alter_bereich.bottom := maximum(neu^.startpos.y, neu^.endpos.y) + 3 * yabstand + maximum(10,pvektor_reihe(neu)^.yoffset + pvektor_reihe(neu)^.bild_hoehe);
					end;

					if neu^.typ = ed_skala then
					{&SB1: neu}
					begin
						alter_bereich.left := alter_bereich.left - 100;
						alter_bereich.right := alter_bereich.right + 100;
						alter_bereich.top := alter_bereich.top - 100;
						alter_bereich.bottom := alter_bereich.bottom + 100;
					end;

					neu^.endpos := position_2;
					neu^.einfuegen_fit;
					if not zwischenspeichern then neu^.zeichnen(DC);{&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
				end;
				ed_ziehen:
				begin
					if not zwischenspeichern then neu^.loeschen_v(DC);{&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}

					alterwert := zieh_pos^.x;
					alterwert2 := zieh_pos^.y;
					zieh_pos^ := position_2;
					neu^.fit_ganze_reihe;
					if neu^.typ >= ed_ausgabe then
					begin
						if (neu^.endpos.x - neu^.startpos.x) < minsize then zieh_pos^.x := alterwert;

						if (neu^.endpos.y - neu^.startpos.y) < minsize then zieh_pos^.y := alterwert2;
					end;

					if neu^.typ = ed_uhr then if not (neu^.s_markiert) then neu^.radius := round(abstand_p_p(neu^.startpos, position_2))
						else neu^.radius := round(abstand_p_p(position_2, neu^.endpos));

					if neu^.typ = ed_feder then
					{&SB1: neu}
					begin
						alter_bereich.left := alter_bereich.left - pfeder(neu)^.breite;{&SB1: neu}
						alter_bereich.right := alter_bereich.right + pfeder(neu)^.breite;
						alter_bereich.top := alter_bereich.top - pfeder(neu)^.breite;
						alter_bereich.bottom := alter_bereich.bottom + pfeder(neu)^.breite;
					end;

					if neu^.typ = ed_pfeilNeu then
					{&SB1: neu}
					begin
						if not ppfeilNeu(neu)^.FesteLaenge then pfeilNeuLaenge := round(sqrt(sqr(ppfeilNeu(neu)^.startpos.x - ppfeilNeu(neu)^.endpos.x) + sqr(ppfeilNeu(neu)^.startpos.y - ppfeilNeu(neu)^.endpos.y)))
						else pfeilNeuLaenge := round(ppfeilNeu(neu)^.laenge);
						alter_bereich.left := alter_bereich.left - pfeilNeuLaenge;
						alter_bereich.right := alter_bereich.right + pfeilNeuLaenge;
						alter_bereich.top := alter_bereich.top - pfeilNeuLaenge;
						alter_bereich.bottom := alter_bereich.bottom + pfeilNeuLaenge;
					end;

					if neu^.typ = ed_vektor then
					{&SB1: neu}
					begin
						alter_bereich.left := alter_bereich.left - 5;{&SB1: neu}
						alter_bereich.right := alter_bereich.right + 5;
						alter_bereich.top := alter_bereich.top - 5;
						alter_bereich.bottom := alter_bereich.bottom + 5;
					end;

					if neu^.typ = ed_widerstandkette then
					{&SB1: neu}
					begin
						alter_bereich.left := alter_bereich.left - pwiderstandkette(neu)^.w_breite;{&SB1: neu}
						alter_bereich.right := alter_bereich.right + pwiderstandkette(neu)^.w_breite;
						alter_bereich.top := alter_bereich.top - pwiderstandkette(neu)^.w_breite;
						alter_bereich.bottom := alter_bereich.bottom + pwiderstandkette(neu)^.w_breite;
					end;

					if neu^.typ = ed_vektor_reihe then
					{&SB72: neu}
					begin
						alter_bereich.left := alter_bereich.left - maximum(10, - pvektor_reihe(neu)^.xoffset);
						alter_bereich.right := alter_bereich.right + maximum(10,pvektor_reihe(neu)^.xoffset + pvektor_reihe(neu)^.bild_breite);
						alter_bereich.top := alter_bereich.top - maximum(10, - pvektor_reihe(neu)^.yoffset);
						alter_bereich.bottom := alter_bereich.bottom + maximum(10,pvektor_reihe(neu)^.yoffset + pvektor_reihe(neu)^.bild_hoehe);
					end;

					if neu^.typ = ed_skala then
					{&SB1: neu}
					begin
						alter_bereich.left := alter_bereich.left - 100;
						alter_bereich.right := alter_bereich.right + 100;
						alter_bereich.top := alter_bereich.top - 100;
						alter_bereich.bottom := alter_bereich.bottom + 100;
					end;

					neu^.ziehen_fit;
					if neu^.typ = ed_vektor_reihe then pvektor_reihe(neu).aktualisiere_elemente;
					if not zwischenspeichern then neu^.zeichnen_v(dc);{&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
				end;

				ed_ziehen_ver:
				begin
					if not zwischenspeichern then neu^.loeschen_v(DC);{&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}

					alterwert := zieh_pos^.y;

					zieh_pos^.y := position_2.y;

					if (neu^.endpos.y - neu^.startpos.y) < minsize then zieh_pos^.y := alterwert;

					if neu^.typ = ed_uhr then if not (neu^.s_markiert) then neu^.radius := round(abstand_p_p(neu^.startpos, position_2))
						else neu^.radius := round(abstand_p_p(position_2, neu^.endpos));
					if not zwischenspeichern then neu^.zeichnen_v(DC);
					{&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
				end;

				ed_ziehen_hor:
				begin
					if not zwischenspeichern then neu^.loeschen_v(DC);{&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}

					alterwert := zieh_pos^.x;

					zieh_pos^.x := position_2.x;

					if (neu^.endpos.x - neu^.startpos.x) < minsize then zieh_pos^.x := alterwert;

					if neu^.typ = ed_uhr then if not (neu^.s_markiert) then neu^.radius := round(abstand_p_p(neu^.startpos, position_2))
						else neu^.radius := round(abstand_p_p(position_2, neu^.endpos));
					if not zwischenspeichern then neu^.zeichnen_v(DC);{&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
				end;

				ed_ziehen_aro:
				begin
					if not zwischenspeichern then neu^.loeschen_v(DC);{&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}

					alterwert := neu^.endpos.x;
					alterwert2 := neu^.startpos.y;

					neu^.startpos.y := position_2.y;
					neu^.endpos.x := position_2.x;
					neu^.fit_Elt_Item;

					if (neu^.endpos.x - neu^.startpos.x) < 15 then
					begin
						neu^.endpos.x := alterwert;
						neu^.fit_Elt_Item;
					end;


					if (neu^.endpos.y - neu^.startpos.y) < 15 then
					begin
						neu^.startpos.y := alterwert2;
						neu^.fit_Elt_Item;
					end;

					if neu^.typ = ed_uhr then if not (neu^.s_markiert) then neu^.radius := round(abstand_p_p(neu^.startpos, position_2))
						else neu^.radius := round(abstand_p_p(position_2, neu^.endpos));
					if not zwischenspeichern then neu^.zeichnen_v(DC);{&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
				end;

				ed_ziehen_alu:
				begin
					if not zwischenspeichern then neu^.loeschen_v(DC);{&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}

					alterwert := neu^.endpos.y;
					alterwert2 := neu^.startpos.x;

					neu^.startpos.x := position_2.x;
					neu^.endpos.y := position_2.y;
					neu^.fit_Elt_Item;

					if (neu^.endpos.x - neu^.startpos.x) < 15 then
					begin
						neu^.startpos.x := alterwert2;
						neu^.fit_Elt_Item;
					end;


					if (neu^.endpos.y - neu^.startpos.y) < 15 then
					begin
						neu^.endpos.y := alterwert;
						neu^.fit_Elt_Item;
					end;

					if neu^.typ = ed_uhr then if not (neu^.s_markiert) then neu^.radius := round(abstand_p_p(neu^.startpos, position_2))
						else neu^.radius := round(abstand_p_p(position_2, neu^.endpos));
					if not zwischenspeichern then neu^.zeichnen_v(DC);{&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
				end;


				ed_verschieben:
				begin
					if neu^.typ = ed_feder then
					{&SB55b: neu}
					begin
						alter_bereich.left := alter_bereich.left - pfeder(neu)^.breite;
						alter_bereich.right := alter_bereich.right + pfeder(neu)^.breite;
						alter_bereich.top := alter_bereich.top - pfeder(neu)^.breite;
						alter_bereich.bottom := alter_bereich.bottom + pfeder(neu)^.breite;
					end;

					if neu^.typ = ed_pfeilNeu then
					{&SB1: neu}
					begin
						if not ppfeilNeu(neu)^.FesteLaenge then pfeilNeuLaenge := round(sqrt(sqr(ppfeilNeu(neu)^.startpos.x - ppfeilNeu(neu)^.endpos.x) + sqr(ppfeilNeu(neu)^.startpos.y - ppfeilNeu(neu)^.endpos.y)))
						else pfeilNeuLaenge := round(ppfeilNeu(neu)^.laenge);
						alter_bereich.left := alter_bereich.left - pfeilNeuLaenge;
						alter_bereich.right := alter_bereich.right + pfeilNeuLaenge;
						alter_bereich.top := alter_bereich.top - pfeilNeuLaenge;
						alter_bereich.bottom := alter_bereich.bottom + pfeilNeuLaenge;
					end;

					if neu^.typ = ed_vektor then
					{&SB55b: neu}
					begin
						alter_bereich.left := alter_bereich.left - 5;
						alter_bereich.right := alter_bereich.right + 5;
						alter_bereich.top := alter_bereich.top - 5;
						alter_bereich.bottom := alter_bereich.bottom + 5;
					end;

					if neu^.typ = ed_widerstandkette then
					{&SB55b: neu}
					begin
						alter_bereich.left := alter_bereich.left - pwiderstandkette(neu)^.w_breite;
						alter_bereich.right := alter_bereich.right + pwiderstandkette(neu)^.w_breite;
						alter_bereich.top := alter_bereich.top - pwiderstandkette(neu)^.w_breite;
						alter_bereich.bottom := alter_bereich.bottom + pwiderstandkette(neu)^.w_breite;
					end;

					if neu^.typ = ed_vektor_reihe then
					{&SB72: neu}
					begin
						alter_bereich.left := alter_bereich.left - maximum(10, - pvektor_reihe(neu)^.xoffset);
						alter_bereich.right := alter_bereich.right + maximum(10,pvektor_reihe(neu)^.xoffset + pvektor_reihe(neu)^.bild_breite);
						alter_bereich.top := alter_bereich.top - maximum(10, - pvektor_reihe(neu)^.yoffset);
						alter_bereich.bottom := alter_bereich.bottom + maximum(10,pvektor_reihe(neu)^.yoffset + pvektor_reihe(neu)^.bild_hoehe);
					end;

					dx := position_2.x - position_1.x;
					dy := position_2.y - position_1.y;
					for fez := 0 to liste^.Count - 1 do schieben(liste^.items^[fez]);
					position_1 := position_2;

					if neu^.typ = ed_vektor_reihe then
					begin
						neu^.ziehen_fit;{&SB72: neu}
						pvektor_reihe(neu).aktualisiere_elemente;
					end;

					if neu^.typ = ed_skala then
					{&SB1: neu}
					begin
						alter_bereich.left := alter_bereich.left - 100;
						alter_bereich.right := alter_bereich.right + 100;
						alter_bereich.top := alter_bereich.top - 100;
						alter_bereich.bottom := alter_bereich.bottom + 100;
					end;
				end;
				ed_gummiband:
				begin
					if not zwischenspeichern then gummiband(DC, position_1, position_2, alte_pos_2)
					else gummiband(scr, position_1, position_2, alte_pos_2);
					{&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
				end;
			end;{case-Auswahl}
		{Jetzt wird das neue Rechteck berechnet (s.o.) }

		if (werkzeug = ed_gummiband) then rechteck(position_1.x, position_1.y, position_2.x, position_2.y, neuer_bereich)
		else
		begin
			rechteck(neu^.startpos.x, neu^.startpos.y, neu^.endpos.x, neu^.endpos.y, neuer_bereich);
		end;
		neuer_bereich.left := neuer_bereich.left - mh - delx - 1;
		neuer_bereich.right := neuer_bereich.right + mh + delx + 1;
		neuer_bereich.top := neuer_bereich.top - mh - dely - 1;
		neuer_bereich.bottom := neuer_bereich.bottom + mh + dely + 2;

{grossbereich ermittelt das Rechteck, in dem beide Rechtecke vollst‰ndig liegen.
		 Dieser Bereich wird neu gezeichnet. }
		grossbereich(alter_bereich, neuer_bereich, uebermalt);

		if liste^.Count <> 0 then
		begin
			ft := 0;
			temppointer := NIL;
			repeat
				if istausgabe(pelement(liste^.items^[ft])) then temppointer := pelement(liste^.items^[ft]);
				inc(ft);
			until (temppointer <> NIL) or (ft = liste^.Count);
		end
		else temppointer := NIL;

		if (temppointer <> NIL) or (werkzeug = ed_einfuegen) then
		{unter den markierten Objekten befindet sich Animationsobjekt}
		begin
			{dann ist Neuzeichnen des Bereichs nˆtig}

			if not zwischenspeichern then invalidaterect(handle, @uebermalt, False);
		end;

		alte_pos_2 := position_2;

		if zwischenspeichern then
		{&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
		begin
			if werkzeug <> ed_gummiband then
			begin
				if erste_bewegung then
				begin
					paint_move(alter_bereich);
					if neu^.typ = ed_schieber then
					begin
						neu^.zeichnen(hintergrund_dc);
					end;

					zeichne_zwischenspeicher(animations_DC, hintergrund_DC);{&SB1: Hintergrundspeicher in Animationsspeicher kopieren}
					ZeichneVideos(False);
					zeichne_zwischenspeicher(canvas.handle, animations_dc);
				end;
				{      if not ((neu^.typ=ed_bitmap) or (neu^.typ=ed_benutzer_bitmap)) then}

					bitblt(animations_dc, alter_bereich.left, alter_bereich.top, alter_bereich.right - alter_bereich.left, alter_bereich.bottom -
						alter_bereich.top, hintergrund_dc, alter_bereich.left, alter_bereich.top, srccopy);
					ZeichneVideos(False);
				setbkmode(scr, transparent);
				{      ppakma(application^.mainwindow)^.global_zwischenspeichern:=false;}
				if werkzeug = ed_verschieben then
				begin
					if neu^.typ < ed_ausgabe then
					begin
						if (neu^.typ = ed_bitmap) or (neu^.typ = ed_benutzer_bitmap) then
						begin
							bitblt(animations_dc, neuer_bereich.left, neuer_bereich.top, neuer_bereich.right - neuer_bereich.left,
								neuer_bereich.bottom - neuer_bereich.top, hintergrund_dc, neuer_bereich.left, neuer_bereich.top, srccopy);
							ZeichneVideos(False);
							neu^.zeichnen(animations_dc);
						end
						else neu^.zeichnen(animations_dc);
					end
					else if erste_bewegung then
					begin
						if neu^.typ = ed_graph then pgrafenfenster(neu)^.update_chart(hintergrund_dc, False);{&SB52d: neu}
						neu^.zeichnen(hintergrund_dc);
					end;
				end
				else
				begin
					neu^.zeichnen_v(animations_dc);
					if erste_bewegung and (neu^.typ >= ed_ausgabe) then
					begin
						neu^.zeichnen(hintergrund_dc);
					end;
				end;
				bitblt(scr, uebermalt.left, uebermalt.top, uebermalt.right - uebermalt.left, uebermalt.bottom -
					uebermalt.top, animations_dc, uebermalt.left, uebermalt.top, srccopy);
				p1.x := alter_bereich.left;
				p1.y := alter_bereich.top;
				p2.x := alter_bereich.right;
				p2.y := alter_bereich.bottom;
				{      zeichne_linie(scr,p1,p2,1,f_Schwarz);}
				{      ppakma(application^.mainwindow)^.global_zwischenspeichern:=true;}
			end;

			ReleaseDC(handle, scr);
		end
		else releasedc(handle, dc);
		erste_bewegung := False;
	end;{anderes werkzeug aktiv }

	{Cursor anpassen}
	if werkzeug = ed_zeiger then
	begin
		if liste^.Count <> 0 then
		begin
			ft := 0;
			neutemp := NIL;
			repeat
				if inmarke(pelement(liste^.items^[ft])) then neutemp := pelement(liste^.items^[ft]);
				inc(ft);
			until (neutemp <> NIL) or (ft = liste^.Count);
		end
		else neutemp := NIL;

		if neutemp <> NIL then
		begin
			altcursor := GetCursor;{&CK22b:neue Zeile}
			case art of
				all: setCursor(loadcursor(0,idc_sizeNWSE));
				ver: setCursor(loadcursor(0,idc_sizeNS));
				hor: setCursor(loadcursor(0,idc_sizeWE));
				aro: setCursor(loadcursor(0,idc_sizeNESW));
				alu: setCursor(loadcursor(0,idc_sizeNESW));
			end;
			if altcursor <> getcursor then DestroyCursor(altcursor);{&CK22c:neue Zeile}
			{Lt.Online-Hilfe ist DestroyCursor nicht notwendig. TatsÑchlich bei den SchrÑgpfeilen aber doch!}
		end
		else setcursor(Loadcursor(0,idc_arrow));
{invalidaterect(handle,nil,false);
			updatewindow(handle);}
	end;
end;

procedure TGEdit.ResetVideos;
var Counter: Longint;
begin
	for Counter := 0 to liste^.Count - 1 do if Pelement(liste^.items^[Counter]).Typ = ed_Video then
	begin
		PVideo(liste^.items^[Counter]).VideoCounter := PVideo(liste^.items^[Counter]).StartFrame;
		PVideo(liste^.items^[Counter]).cVideo.Seek(PVideo(liste^.items^[Counter]).StartFrame);
	end;
end;

procedure TGEdit.ResetPos;
var
	fez: Longint;
	procedure zuruecksetzen(p: Pointer);
	begin{Zuruecksetzen}
		PElement(P)^.ResetPosition;
	end;{Zuruecksetzen}
begin{ResetPos}
	ResetVideos;
	for fez := 0 to liste^.Count - 1 do zuruecksetzen(liste^.items^[fez]);
	neu_zeichnen;
	updateWindow(handle);
end;{ResetPos}

procedure TGEdit.ResetLoaded;
var
	fez: Longint;
begin
	for fez := 0 to liste^.Count - 1 do PElement(liste^.items^[fez]).ResetLoaded;
end;

procedure Tgedit.FormMouseUp(Sender: TObject; Button: TMouseButton;
	Shift: TShiftState; X, Y: Integer);
var
	DC, scr: HDC;
	fez: Longint;
	procedure LoescheMarkierteObjekte(Teil: PElement);
	var
		recht: TRect;
	begin
		if not PEbene(Ebenen.Items[Teil.Ebene]).Daten.Sichtbar then exit;
		if teil^.markiert then
		begin
{ teil^.loeschen_alt(DC);
			 teil^.loeschen_v(DC);}
			{Die alte Position wird zum Neuzeichnen markiert :}
{%Pk2v: evtl. ist hier ƒnderung nˆtig, um bei Reihenelementen den neuen Bereich
		zu bestimmen, der neu gezeichnet werden soll}
			if not pakmaform.global_zwischenspeichern then
			begin
				setrect(recht, teil^.startp_alt.x - 5,teil^.startp_alt.y - 5,teil^.endp_alt.x + 5,teil^.endp_alt.y + 5);
				invalidaterect(handle, @recht, True);
			end;
		end;
	end;
	procedure ZeichneMarkierteObjekte(Teil: PElement);
	var
		recht: TRect;
	begin
		if not PEbene(Ebenen.Items[Teil.Ebene]).Daten.Sichtbar then exit;
		if Teil^.markiert then
		begin
{  teil^.beleg_bereich(recht);
				 dec(recht.left,5);
				 dec(recht.top,5);
				 inc(recht.right,5);
				 inc(recht.bottom,5);
				 invalidaterect(handle,@recht,true);}

			if not zwischenspeichern then {&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
				if Teil^.Typ in [ed_grossanzeige, ed_schieber, ed_graph, ed_zeigerinstrument, ed_balken]{&CK19c} then
				begin{&CK16a: frÅher gab es nur den ELSE-Teil}
					recht.left := teil^.startpos.x - 3;
					recht.right := teil^.endpos.x + 3;
					recht.top := teil^.startpos.y - 3;
					recht.bottom := teil^.endpos.y + 3;
					invalidaterect(handle, @recht, True);
					recht.left := teil^.startp_alt.x - 5;
					recht.right := teil^.endp_alt.x + 5;
					recht.top := teil^.startp_alt.y - 5;
					recht.bottom := teil^.endp_alt.y + 5;
					invalidaterect(handle, @recht, True);
				end
				else
				begin
					if not zwischenspeichern then if teil^.typ <> ed_bitmap then Teil^.loeschen(DC);
					{&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}

					Teil^.zeichnen(DC);
				end;
		end;
	end;
	procedure band_auswerten;
	var
		DC, scr: HDC;
		band_bereich: TRect;
		fez2: Longint;
		procedure im_rechteck(Teil: PElement);
		begin{im_rechteck}
			if not PEbene(Ebenen.Items[Teil.Ebene]).Daten.Sichtbar then exit;
			teil^.liegt_innerhalb(DC, band_bereich);
		end;{im_rechteck}
	begin{Band_auswerten}
		if not aendern_gr then exit;{&CK26j: Editiersperre erweitert}
		{CK26o: neue Zeile erweitert Editiersperre}
		rechteck(position_1.x, position_1.y, position_2.x, position_2.y, band_bereich);
		if zwischenspeichern then
		{&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
		begin
			scr := getDC(handle);{&SB1: In Animationsspeicher malen}
			dc := animations_dc;
		end
		else dc := getdc(handle);

		Gummiband(DC, position_1, position_2, position_1);
		for fez2 := 0 to liste^.Count - 1 do im_rechteck(liste^.items^[fez2]);
		band_bereich.right := band_bereich.right + 1;
		band_bereich.bottom := band_bereich.bottom + 1;
{invalidaterect(handle,@band_bereich,false);
			 updatewindow(handle);}

		if zwischenspeichern then
		{&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
		begin
			(*				 zeichne_zwischenspeicher(scr,dc); {&SB1: Animationsspeicher auf Bildschirm kopieren}*)
			releaseDC(handle, scr);
		end
		else releasedc(handle, dc);
	end;{Band_auswerten}
begin{wmbuttonup}
	if Abs_Nullpunkt_Gewaehlt then exit;
	if pakmaform.sperre_eingaben <> seKeine then
	begin
		Neu_Zeichnen;
		exit;
	end;
	if not pakmaform.entwicklungsmodus or (hkern <> 0) then exit;
	if (pakmaform.sperre_eingaben <> sekeine) and (button = mbright) then exit;
	if not (ssdouble in shift) then
	begin
		clipCursor(NIL);
		if zwischenspeichern then
		{&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
		begin
			scr := GetDC(handle);{&SB1: In Animationsspeicher malen}
			dc := animations_dc;
		end
		else dc := getdc(handle);
		if Objekt_wurde_verschoben then
		begin
			for fez := 0 to liste^.Count - 1 do LoescheMarkierteObjekte(liste^.items^[fez]);
			for fez := 0 to liste^.Count - 1 do ZeichneMarkierteObjekte(liste^.items^[fez]);
			Objekt_wurde_verschoben := False;
			{updatewindow(handle);}
		end;
	end;

	case werkzeug of
		ed_einfuegen:
		begin
			werkzeug := altes_werkzeug;
			ob_zeiger;
			if (neu^.startpos.x = neu^.endpos.x) and
				(neu^.startpos.y = neu^.endpos.y) and
				(neu^.typ <> ed_text) and
				(neu^.typ <> ed_bitmap) and
				(neu^.typ <> ed_benutzer_bitmap) and
				(neu^.typ <> ed_video) then
			begin
				dispose(neu, done);
				neu := NIL;
				messagebeep(0){'Leere' Objekte der L‰nge und Fl‰che 0 werden nicht erzeugt ! }
			end
			else
			begin
				neu.Name := pakmaform.getNewElementName(neu);
				liste.insert(neu);
				if not neu^.eigenschaften(@self) then
				begin
					werkzeug := ed_zeiger;
					dispose(neu, done);
					liste.Delete(neu);
					neu := NIL;
					neu_zeichnen;
				end;
				if animationselementeuebersichtform.showing then animationselementeuebersichtform.Update;
			end;
		end;

		ed_ziehen:
		begin
			neu^.verschiebe_rel_nullpunkt;
			neu^.verschiebe_abs_versatz;
			werkzeug := ed_zeiger;
			if not zwischenspeichern then if neu^.s_markiert or neu^.e_markiert then
				begin
					invalidaterect(handle, NIL, True);
					updatewindow(handle);
				end;
		end;

		ed_ziehen_ver:
		begin
			neu^.verschiebe_rel_nullpunkt;
			neu^.verschiebe_abs_versatz;
			werkzeug := ed_zeiger;
		end;

		ed_ziehen_hor:
		begin
			neu^.verschiebe_rel_nullpunkt;
			neu^.verschiebe_abs_versatz;
			werkzeug := ed_zeiger;
		end;

		ed_ziehen_aro:
		begin
			neu^.verschiebe_rel_nullpunkt;
			neu^.verschiebe_abs_versatz;
			werkzeug := ed_zeiger;
		end;

		ed_ziehen_alu:
		begin
			neu^.verschiebe_rel_nullpunkt;
			neu^.verschiebe_abs_versatz;
			werkzeug := ed_zeiger;
		end;

		ed_verschieben:
		begin
			neu^.verschiebe_rel_nullpunkt;
			neu^.verschiebe_abs_versatz;
			werkzeug := ed_zeiger;
			if not zwischenspeichern then if neu^.s_markiert or neu^.e_markiert then
				begin
					invalidaterect(handle, NIL, True);
					updatewindow(handle);
				end;
		end;

		ed_gummiband:
		begin
			werkzeug := ed_zeiger;
			band_auswerten;
		end;

		ed_rel_nullpunkt: werkzeug := ed_zeiger;
	end;

	(*   setwindowpos(HKern,hwnd_top,0,0,0,0,swp_nosize);   {&CK28:neu:Kern in Vordergrund}*)

	if neu <> NIL then
	{&SB110: neu}
	begin
		linienfarbe := neu^.l_farbe;
		liniendicke := neu^.liniendicke;
		linienmuster := neu^.linienmuster;
		fuellfarbe := neu^.f_farbe;
	end;
	updatemenu(False);

	if aendern_gr then redraw(False);

	if (neu <> NIL) then
	begin
		pelement(neu).zeichne_marken(dc);
		pelement(neu).zeichne_nullpunkt(dc, markierte);
	end;

	if zwischenspeichern then
	{&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
	begin
		zeichne_zwischenspeicher(canvas, animations_canvas);
		ReleaseDC(handle, scr);
	end
	else
	begin
		releasedc(handle, dc);
		neu_zeichnen;
	end;
	if animationselementeuebersichtform.showing then animationselementeuebersichtform.Update;
end;

procedure TGEdit.Ob_Zeiger;
begin
	werkzeug := ed_zeiger;
	updatemenu(True);
end;

procedure TGEdit.Ob_zlinie;
begin{}
	if neu <> NIL then neu.markiert_false;
	neu := NIL;
	neu_zeichnen;
  werkzeug := ed_zlinie;
  updatemenu(True);
end;{}

procedure TGEdit.Ob_zRechteck;
begin{}
  if neu <> NIL then neu.markiert_false;
  neu := NIL;
  neu_zeichnen;
  werkzeug := ed_zrechteck;
  updatemenu(True);
end;{}

procedure TGEdit.Ob_vektor;
begin{}
  if neu <> NIL then neu.markiert_false;
  neu := NIL;
  neu_zeichnen;
  werkzeug := ed_vektor;
  updatemenu(True);
end;{}

procedure TGEdit.Ob_feder;
begin{}
  if neu <> NIL then neu.markiert_false;
  neu := NIL;
  neu_zeichnen;
  werkzeug := ed_feder;
  updatemenu(True);
end;{}

procedure TGEdit.Ob_Widerstandkette;
begin{}
  if neu <> NIL then neu.markiert_false;
  neu := NIL;
  neu_zeichnen;
  werkzeug := ed_Widerstandkette;
  updatemenu(True);
end;{}

procedure TGEdit.Ob_kreis;
begin{}
  if neu <> NIL then neu.markiert_false;
  neu := NIL;
  neu_zeichnen;
  werkzeug := ed_kreis;
  updatemenu(True);
end;{}

procedure TGEdit.Ob_uhr;
begin{}
  if neu <> NIL then neu.markiert_false;
  neu := NIL;
  neu_zeichnen;
  werkzeug := ed_uhr;
  updatemenu(True);
end;{}

procedure TGEdit.Ob_text;
begin{}
	if neu <> NIL then neu.markiert_false;
	neu := NIL;
	neu_zeichnen;
	werkzeug := ed_text;
	updatemenu(True);
end;{}

procedure TGEdit.Ob_skala;
begin{}
	if neu <> NIL then neu.markiert_false;
	neu := NIL;
	neu_zeichnen;
	werkzeug := ed_skala;
	updatemenu(True);
end;{}

procedure TGEdit.Ob_Bitmap;
begin{}
  if neu <> NIL then neu.markiert_false;
  neu := NIL;
  neu_zeichnen;
  werkzeug := ed_bitmap;
  updatemenu(True);
end;{}

procedure TGEdit.Ob_Pfeil;
begin{}
	if neu <> NIL then neu.markiert_false;
	neu := NIL;
	neu_zeichnen;
	werkzeug := ed_pfeil;
	updatemenu(True);
end;{}

procedure TGEdit.Ob_PfeilNeu;
begin{}
	if neu <> NIL then neu.markiert_false;
	neu := NIL;
	neu_zeichnen;
	werkzeug := ed_pfeilNeu;
	updatemenu(True);
end;{}

procedure TGEdit.Ob_vektor_Reihe;
begin{}
  if neu <> NIL then neu.markiert_false;
  neu := NIL;
  neu_zeichnen;
  werkzeug := ed_vektor_Reihe;
  updatemenu(True);
end;{}

procedure TGEdit.Ob_Benutzer_Bitmap;
begin{}
  if neu <> NIL then neu.markiert_false;
  neu := NIL;
  neu_zeichnen;
	werkzeug := ed_benutzer_bitmap;
  updatemenu(True);
end;{}

procedure TGEdit.Ob_dreieck;
begin{}
	if neu <> NIL then neu.markiert_false;
	neu := NIL;
	neu_zeichnen;
	werkzeug := ed_dreieck;
	updatemenu(True);
end;{}

procedure TGEdit.Ob_video;
begin{}
	if neu <> NIL then neu.markiert_false;
	neu := NIL;
	neu_zeichnen;
	werkzeug := ed_video;
	updatemenu(True);
end;{}

procedure Tgedit.FormActivate(Sender: TObject);
var AltTopAusgabe: Integer;
begin
	if EbenenForm.bGruppeAendern.Enabled and (pakmaform.alttopausgabe <> ausgabe_nr) then EbenenForm.cebenengruppeClick(Self);
	zeichnen := False;
  if fenster_reihenfolge_aendern > 0 then
  {&SB44: neu}
  begin
    //		fenster_nach_vorne(self); {&SB43: neu}
    if not angeordnet then
    begin
      dec(fenster_reihenfolge_aendern);
      rangfolge_nr := fenster_reihenfolge_aendern;
      angeordnet := True;
    end;
    if fenster_reihenfolge_aendern = 0 then
    begin
      fenster_reihenfolge_aendern := -1;
			Messagedlg({$ifdef fra}'The order of the windows has been changed successfuly.'
        {$else}{$ifdef usa}'The order of the windows has been changed successfuly.'
        {$else}'Die Reihenfolge der Fenster wurde erfolgreich ge‰ndert.'{$endif}{$endif}, mtInformation, [mbOK], 0);
    end;
  end;

  aendere_hauptmenue(id_menue_ausgaben);{&SB9: ersetzt obige ausgeklammerte Anweisung}

	aktuell_liniendicke := liniendicke;{&SB102: neu}
	aktuell_linienmuster := linienmuster;

	{&SB110: ge‰ndert};
	IstAktiv := True;

	GetVariabData;

	if not closeall then pakmaform.topausgabe := ausgabe_nr;
	AltTopAusgabe := Pakmaform.AltTopAusgabe;
	pakmaform.alttopausgabe := pakmaform.topausgabe;
	if animationselementeuebersichtform.showing then animationselementeuebersichtform.Update;
	updateMenu(False);
	Ebenenform.Update;
	Pakmaform.bAusgabefensterVorher.Enabled := Pakmaform.AltTopAusgabe > 0;
	Pakmaform.bAusgabefensterNachher.Enabled := Pakmaform.AltTopAusgabe < Pakmaform.Ausgaben.Count - 1;
	if AltTopAusgabe <> Pakmaform.TopAusgabe then
  begin
  	Pakmaform.AusschneidenFenster := nil;
		if Pakmaform.VerschiebenListe <> nil then Dispose(Pakmaform.VerschiebenListe, Done);
    Pakmaform.VerschiebenListe := nil;
		Ebenenform.cEbenenGruppeClick(nil);
		Ebenenform.cEbenenClick(nil);
	end;
end;

procedure tgedit.updatemenu(zeichne_elemente: Boolean);
var
	pz: Integer;
	procedure anpassen(Teil: Pelement);
	begin
		if Teil^.markiert then
		begin
			Teil^.f_farbe := fuellfarbe;
			Teil^.l_farbe := linienfarbe;

			teil^.liniendicke := liniendicke;{&SB102: neu}
			teil^.linienmuster := linienmuster;
		end;
	end;
var
	anz_marken: Integer;
	mf_ausg_ele, mf_ausg_edit, mf_ani_ele, mf_ani_edit, mf_ani_uebersicht: Boolean;
begin{UpdateMenu}

	anz_marken := 0;
	if not closeall then anz_marken := zaehle_marken;

	if not aendern_gr then
	begin{&CK26r: Block neu eingefÅgt}
		mf_ausg_edit := True;
		mf_ausg_ele := False;
		mf_ani_edit := False;
		mf_ani_ele := False;
		mf_ani_uebersicht := false;
	end
	else if not aendern then
	begin
		mf_ausg_edit := False;
		mf_ausg_ele := PEbene(Ebenen.Items[AktiveEbene]).Daten.Sichtbar;
		mf_ani_edit := True;
		mf_ani_ele := False;
		mf_ani_uebersicht := false;
	end
	else
	begin
		mf_ausg_edit := False;
		mf_ausg_ele := not CloseAll and PEbene(Ebenen.Items[AktiveEbene]).Daten.Sichtbar;
		mf_ani_edit := False;
		mf_ani_ele := not CloseAll and PEbene(Ebenen.Items[AktiveEbene]).Daten.Sichtbar;
		mf_ani_uebersicht := true;
	end;

	pakmaform.meditieren_gr.Enabled := mf_ausg_edit;

	pakmaform.mSchieberSchalter.Enabled := mf_ausg_ele;
	pakmaform.mgrossanzeige.Enabled := mf_ausg_ele;
	pakmaform.mGraphendarstellung.Enabled := mf_ausg_ele;
	pakmaform.mBalkendarstellung.Enabled := mf_ausg_ele;
	pakmaform.mzeigerinstrument.Enabled := mf_ausg_ele;

	pakmaform.mloeschen_ausgaben.Enabled := False;
	pakmaform.mausschneiden2.Enabled := False;
	pakmaform.mkopieren2.Enabled := False;
	if not closeall and not projekt_laedt_gerade and (Liste <> NIL) then for pz := 0 to liste.Count - 1 do if pelement(liste.items[pz]).markiert then
			begin
				pakmaform.mloeschen_ausgaben.Enabled :=  True;
				pakmaform.mausschneiden2.Enabled :=  True;
				pakmaform.mkopieren2.Enabled := True;
			end;
	pakmaform.meinfuegen2.Enabled := (pakmaform.ablage.Count > 0) and not CloseAll and PEbene(Ebenen.Items[AktiveEbene]).Daten.Sichtbar;

	pakmaform.mEditieren.Enabled := not aendern or pakmaform.gerade_geladen;

	pakmaform.mlinie.Enabled := mf_ani_ele;
	pakmaform.mrechteck.Enabled := mf_ani_ele;
	pakmaform.mvektor.Enabled := mf_ani_ele;
	pakmaform.mbreitpfeil.Enabled := mf_ani_ele;
	pakmaform.mtext.Enabled := mf_ani_ele;
	pakmaform.muhr.Enabled := mf_ani_ele;
	pakmaform.mbitmap.Enabled := mf_ani_ele;
	pakmaform.mkreis.Enabled := mf_ani_ele;
	pakmaform.mfeder.Enabled := mf_ani_ele;
	pakmaform.mskala.Enabled := mf_ani_ele;
	pakmaform.mvideo.Enabled := mf_ani_ele;
	pakmaform.mrechteckkette.Enabled := mf_ani_ele;
	pakmaform.mreihenvektor.Enabled := mf_ani_ele;
	pakmaform.mbenutzerdefiniertesbitmap.Enabled := mf_ani_ele;
	pakmaform.mdreieck.Enabled := mf_ani_ele;
	pakmaform.manimationselementeuebersicht.Enabled := mf_ani_uebersicht;
	pakmaform.mBeziehungenzeigen2.Enabled := mf_ani_ele;

	pakmaform.mBeziehungenzeigen.Enabled := mf_ani_ele;

	pakmaform.mHintergrundbildexportieren.Enabled := bild_status <> id_bild_keines;

	if aendern then
	begin
		pakmaform.mMasterpunkt.Enabled := anz_marken = 1;

		pakmaform.mBezugsGraphBalken.Enabled := (neu <> NIL) and ((neu^.typ = ed_graph) or (neu^.typ = ed_balken));

		if (werkzeug = ed_zeiger) and (neu <> NIL) and (anz_marken = 1) and {&SB115: ge‰ndert}
			(not (((neu^.typ = ed_vektor_Reihe) or (neu^.typ = ed_pfeil) or (neu^.typ = ed_uhr)) and
			(neu^.e_markiert))) then
		begin
			pakmaform.mfixiert.Enabled := True;
			pakmaform.mrelativ.Enabled := True;
			pakmaform.mabsolut.Enabled := True;
			pakmaform.mabsolutenNullpunktwaehlen.Enabled := ((pelement(neu).s_markiert) and (pelement(neu).s_s.st.typ = absolut)) or ((pelement(neu).e_markiert) and (pelement(neu).e_s.st.typ = absolut));
			pakmaform.mrelativenNullpunktwaehlen.Enabled := (((pelement(neu).s_markiert) and (pelement(neu).s_s.st.typ = absolut)) or ((pelement(neu).e_markiert) and (pelement(neu).e_s.st.typ = absolut))) and
				(bezug_index <> -1);
			pakmaform.mNullpunktloeschen.Enabled := not ((neu^.s_markiert and neu^.s_s.st.null_noch_setzen) or (neu^.e_markiert and neu^.e_s.st.null_noch_setzen));
			pakmaform.mkonstanteForm.Enabled := True;
		end
		else
		begin
			pakmaform.mfixiert.Enabled := False;
			pakmaform.mrelativ.Enabled := False;
			pakmaform.mabsolut.Enabled := False;
			pakmaform.mabsolutenNullpunktwaehlen.Enabled := False;
			pakmaform.mrelativenNullpunktwaehlen.Enabled := False;
			pakmaform.mNullpunktloeschen.Enabled := False;
			pakmaform.mkonstanteForm.Enabled := False;
		end;

		pakmaform.mNachlaeufer.Enabled := (werkzeug = ed_zeiger) and (anz_marken = 1) and (bezug_index <> -1) and
			{&SB115: ge‰ndert} not (((neu^.typ = ed_vektor) or (neu^.typ = ed_vektor_Reihe)) and (neu^.e_markiert));

		if not closeall then if werkzeug = ed_zeiger then if zeichne_elemente then for pz := 0 to liste^.Count - 1 do anpassen(pelement(liste^.items[pz]));

		if werkzeug = ed_zlinie then
		begin
			pakmaform.mLinie.Checked := True;
			screen.cursor := cur_linie;
		end
		else pakmaform.mLinie.Checked := False;

		if werkzeug = ed_zrechteck then
		begin
			pakmaform.mrechteck.Checked := True;
			screen.cursor := cur_rechteck;
		end
		else pakmaform.mrechteck.Checked := False;

		if werkzeug = ed_vektor then
		begin
			pakmaform.mvektor.Checked := True;
			screen.cursor := cur_vektor;
		end
		else pakmaform.mvektor.Checked := False;

		if werkzeug = ed_feder then
		begin
			pakmaform.mfeder.Checked := True;
			screen.cursor := cur_feder;
		end
		else pakmaform.mfeder.Checked := False;

		if werkzeug = ed_skala then
		begin
			pakmaform.mskala.Checked := True;
			screen.cursor := cur_skala;
		end
		else pakmaform.mfeder.Checked := False;

		if werkzeug = ed_widerstandkette then
		begin
			pakmaform.mrechteckkette.Checked := True;
			screen.cursor := cur_widerstandkette;
		end
		else pakmaform.mrechteckkette.Checked := False;

		if werkzeug = ed_kreis then
		begin
			pakmaform.mkreis.Checked := True;
			screen.cursor := cur_kreis;
		end
		else pakmaform.mkreis.Checked := False;

		if werkzeug = ed_uhr then
		begin
			pakmaform.muhr.Checked := True;
			screen.cursor := cur_uhr;
		end
		else pakmaform.muhr.Checked := False;

		if werkzeug = ed_text then
		begin
			pakmaform.mtext.Checked := True;
			screen.cursor := cur_text;
		end
		else pakmaform.mtext.Checked := False;

		if werkzeug = ed_skala then
		begin
			pakmaform.mskala.Checked := True;
			screen.cursor := cur_skala;
		end
		else pakmaform.mskala.Checked := False;

		if werkzeug = ed_bitmap then
		begin
			pakmaform.mbitmap.Checked := True;
			screen.cursor := cur_bitmap;
		end
		else pakmaform.mbitmap.Checked := False;

(*		if werkzeug = ed_pfeil then
		begin
			pakmaform.mbreitpfeil.Checked := True;
			screen.cursor := cur_pfeil;
		end
		else pakmaform.mbreitpfeil.Checked := False;*)

		if werkzeug = ed_pfeilNeu then
		begin
			pakmaform.mbreitpfeil.Checked := True;
			screen.cursor := cur_pfeil;
		end
		else pakmaform.mbreitpfeil.Checked := False;

		if werkzeug = ed_vektor_reihe then
		begin
			pakmaform.mreihenvektor.Checked := True;
			screen.cursor := cur_vektor_reihe;
		end
		else pakmaform.mreihenvektor.Checked := False;

		if werkzeug = ed_benutzer_bitmap then
		begin
			pakmaform.mbenutzerdefiniertesbitmap.Checked := True;
			screen.cursor := cur_benutzer_bitmap;
		end
		else pakmaform.mbenutzerdefiniertesbitmap.Checked := False;

		if werkzeug = ed_dreieck then
		begin
			pakmaform.mdreieck.Checked := True;
			screen.cursor := cur_dreieck;
		end
		else pakmaform.mdreieck.Checked := False;

		if werkzeug = ed_video then
		begin
			pakmaform.mvideo.Checked := True;
			screen.cursor := cur_video;
		end
		else pakmaform.mvideo.Checked := False;

		if (werkzeug = ed_zeiger) and (pakmaform.sperre_eingaben = sekeine) then screen.cursor := crdefault;

		pakmaform.mlschwarz.Checked := linienfarbe = f_schwarz;
		pakmaform.mlweiss.Checked := linienfarbe = f_weiss;
		pakmaform.mlblau.Checked := linienfarbe = f_blau;
		pakmaform.mlrot.Checked := linienfarbe = f_rot;
		pakmaform.mlgruen.Checked := linienfarbe = f_gruen;
		pakmaform.mlgelb.Checked := linienfarbe = f_gelb;
		pakmaform.mltuerkis.Checked := linienfarbe = f_tuerkis;
		pakmaform.mlviolett.Checked := linienfarbe = f_violett;

		pakmaform.mftransparent.Checked := fuellfarbe = f_keine;
		pakmaform.mfschwarz.Checked := fuellfarbe = f_schwarz;
		pakmaform.mfweiss.Checked := fuellfarbe = f_weiss;
		pakmaform.mfblau.Checked := fuellfarbe = f_blau;
		pakmaform.mfrot.Checked := fuellfarbe = f_rot;
		pakmaform.mfgruen.Checked := fuellfarbe = f_gruen;
		pakmaform.mfgelb.Checked := fuellfarbe = f_gelb;
		pakmaform.mftuerkis.Checked := fuellfarbe = f_tuerkis;
		pakmaform.mfviolett.Checked := fuellfarbe = f_violett;

		pakmaform.mdkeine.Checked := liniendicke = 0;
		pakmaform.mdduenn.Checked := liniendicke = 1;
		pakmaform.mdmittel.Checked := liniendicke = 2;
		pakmaform.mddick.Checked := liniendicke = 3;
		pakmaform.mdsehrdick.Checked := liniendicke = 4;

		pakmaform.masolid.Checked := linienmuster = ps_solid;
		pakmaform.madash.Checked := linienmuster = ps_dash;
		pakmaform.madot.Checked := linienmuster = ps_dot;
		pakmaform.madashdot.Checked := linienmuster = ps_dashdot;
		pakmaform.madashdotdot.Checked := linienmuster = ps_dashdotdot;

		neueelementeform.update;
	end;{ƒndern mˆglich}
	pakmaform.updatemenuitems(self);
end;

procedure standard_palette(pal: plogpalette);
var
	entry_nr: Longint;
	i: Integer;
begin
	with pal^ do
	begin
		palnumentries := 255;
		palversion := $0300;
		entry_nr := 0;
		palpalentry[entry_nr].pered := 0;
		palpalentry[entry_nr].peblue := 0;
		palpalentry[entry_nr].pegreen := 0;
		inc(entry_nr);
    palpalentry[entry_nr].pered := 51;
    palpalentry[entry_nr].peblue := 0;
    palpalentry[entry_nr].pegreen := 0;
		inc(entry_nr);
    palpalentry[entry_nr].pered := 102;
    palpalentry[entry_nr].peblue := 0;
    palpalentry[entry_nr].pegreen := 0;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 153;
    palpalentry[entry_nr].peblue := 0;
    palpalentry[entry_nr].pegreen := 0;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 204;
    palpalentry[entry_nr].peblue := 0;
    palpalentry[entry_nr].pegreen := 0;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 255;
    palpalentry[entry_nr].peblue := 0;
    palpalentry[entry_nr].pegreen := 0;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 0;
    palpalentry[entry_nr].peblue := 0;
    palpalentry[entry_nr].pegreen := 51;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 51;
    palpalentry[entry_nr].peblue := 0;
    palpalentry[entry_nr].pegreen := 51;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 102;
    palpalentry[entry_nr].peblue := 0;
    palpalentry[entry_nr].pegreen := 51;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 153;
    palpalentry[entry_nr].peblue := 0;
    palpalentry[entry_nr].pegreen := 51;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 204;
    palpalentry[entry_nr].peblue := 0;
    palpalentry[entry_nr].pegreen := 51;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 255;
    palpalentry[entry_nr].peblue := 0;
    palpalentry[entry_nr].pegreen := 51;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 0;
    palpalentry[entry_nr].peblue := 0;
    palpalentry[entry_nr].pegreen := 102;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 51;
    palpalentry[entry_nr].peblue := 0;
    palpalentry[entry_nr].pegreen := 102;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 102;
    palpalentry[entry_nr].peblue := 0;
    palpalentry[entry_nr].pegreen := 102;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 153;
    palpalentry[entry_nr].peblue := 0;
    palpalentry[entry_nr].pegreen := 102;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 204;
    palpalentry[entry_nr].peblue := 0;
    palpalentry[entry_nr].pegreen := 102;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 255;
    palpalentry[entry_nr].peblue := 0;
    palpalentry[entry_nr].pegreen := 102;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 0;
    palpalentry[entry_nr].peblue := 0;
    palpalentry[entry_nr].pegreen := 153;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 51;
    palpalentry[entry_nr].peblue := 0;
    palpalentry[entry_nr].pegreen := 153;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 102;
    palpalentry[entry_nr].peblue := 0;
    palpalentry[entry_nr].pegreen := 153;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 153;
    palpalentry[entry_nr].peblue := 0;
    palpalentry[entry_nr].pegreen := 153;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 204;
    palpalentry[entry_nr].peblue := 0;
    palpalentry[entry_nr].pegreen := 153;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 255;
    palpalentry[entry_nr].peblue := 0;
    palpalentry[entry_nr].pegreen := 153;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 0;
    palpalentry[entry_nr].peblue := 0;
    palpalentry[entry_nr].pegreen := 204;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 51;
    palpalentry[entry_nr].peblue := 0;
    palpalentry[entry_nr].pegreen := 204;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 102;
    palpalentry[entry_nr].peblue := 0;
    palpalentry[entry_nr].pegreen := 204;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 153;
    palpalentry[entry_nr].peblue := 0;
    palpalentry[entry_nr].pegreen := 204;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 204;
    palpalentry[entry_nr].peblue := 0;
    palpalentry[entry_nr].pegreen := 204;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 255;
    palpalentry[entry_nr].peblue := 0;
    palpalentry[entry_nr].pegreen := 204;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 0;
    palpalentry[entry_nr].peblue := 0;
    palpalentry[entry_nr].pegreen := 255;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 51;
    palpalentry[entry_nr].peblue := 0;
    palpalentry[entry_nr].pegreen := 255;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 102;
    palpalentry[entry_nr].peblue := 0;
    palpalentry[entry_nr].pegreen := 255;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 153;
    palpalentry[entry_nr].peblue := 0;
    palpalentry[entry_nr].pegreen := 255;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 204;
    palpalentry[entry_nr].peblue := 0;
    palpalentry[entry_nr].pegreen := 255;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 255;
    palpalentry[entry_nr].peblue := 0;
    palpalentry[entry_nr].pegreen := 255;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 0;
    palpalentry[entry_nr].peblue := 51;
    palpalentry[entry_nr].pegreen := 0;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 51;
    palpalentry[entry_nr].peblue := 51;
    palpalentry[entry_nr].pegreen := 0;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 102;
    palpalentry[entry_nr].peblue := 51;
    palpalentry[entry_nr].pegreen := 0;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 153;
    palpalentry[entry_nr].peblue := 51;
    palpalentry[entry_nr].pegreen := 0;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 204;
    palpalentry[entry_nr].peblue := 51;
    palpalentry[entry_nr].pegreen := 0;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 255;
    palpalentry[entry_nr].peblue := 51;
    palpalentry[entry_nr].pegreen := 0;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 0;
    palpalentry[entry_nr].peblue := 51;
    palpalentry[entry_nr].pegreen := 51;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 51;
    palpalentry[entry_nr].peblue := 51;
    palpalentry[entry_nr].pegreen := 51;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 102;
    palpalentry[entry_nr].peblue := 51;
    palpalentry[entry_nr].pegreen := 51;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 153;
    palpalentry[entry_nr].peblue := 51;
    palpalentry[entry_nr].pegreen := 51;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 204;
    palpalentry[entry_nr].peblue := 51;
    palpalentry[entry_nr].pegreen := 51;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 255;
    palpalentry[entry_nr].peblue := 51;
    palpalentry[entry_nr].pegreen := 51;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 0;
    palpalentry[entry_nr].peblue := 51;
    palpalentry[entry_nr].pegreen := 102;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 51;
    palpalentry[entry_nr].peblue := 51;
    palpalentry[entry_nr].pegreen := 102;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 102;
    palpalentry[entry_nr].peblue := 51;
    palpalentry[entry_nr].pegreen := 102;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 153;
    palpalentry[entry_nr].peblue := 51;
    palpalentry[entry_nr].pegreen := 102;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 204;
    palpalentry[entry_nr].peblue := 51;
    palpalentry[entry_nr].pegreen := 102;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 255;
    palpalentry[entry_nr].peblue := 51;
    palpalentry[entry_nr].pegreen := 102;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 0;
    palpalentry[entry_nr].peblue := 51;
    palpalentry[entry_nr].pegreen := 153;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 51;
    palpalentry[entry_nr].peblue := 51;
    palpalentry[entry_nr].pegreen := 153;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 102;
    palpalentry[entry_nr].peblue := 51;
    palpalentry[entry_nr].pegreen := 153;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 153;
    palpalentry[entry_nr].peblue := 51;
    palpalentry[entry_nr].pegreen := 153;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 204;
    palpalentry[entry_nr].peblue := 51;
    palpalentry[entry_nr].pegreen := 153;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 255;
    palpalentry[entry_nr].peblue := 51;
    palpalentry[entry_nr].pegreen := 153;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 0;
    palpalentry[entry_nr].peblue := 51;
    palpalentry[entry_nr].pegreen := 204;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 51;
    palpalentry[entry_nr].peblue := 51;
    palpalentry[entry_nr].pegreen := 204;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 102;
    palpalentry[entry_nr].peblue := 51;
    palpalentry[entry_nr].pegreen := 204;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 153;
    palpalentry[entry_nr].peblue := 51;
    palpalentry[entry_nr].pegreen := 204;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 204;
    palpalentry[entry_nr].peblue := 51;
    palpalentry[entry_nr].pegreen := 204;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 255;
    palpalentry[entry_nr].peblue := 51;
    palpalentry[entry_nr].pegreen := 204;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 0;
    palpalentry[entry_nr].peblue := 51;
    palpalentry[entry_nr].pegreen := 255;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 51;
    palpalentry[entry_nr].peblue := 51;
    palpalentry[entry_nr].pegreen := 255;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 102;
    palpalentry[entry_nr].peblue := 51;
    palpalentry[entry_nr].pegreen := 255;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 153;
    palpalentry[entry_nr].peblue := 51;
    palpalentry[entry_nr].pegreen := 255;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 204;
    palpalentry[entry_nr].peblue := 51;
    palpalentry[entry_nr].pegreen := 255;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 255;
    palpalentry[entry_nr].peblue := 51;
    palpalentry[entry_nr].pegreen := 255;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 0;
    palpalentry[entry_nr].peblue := 102;
    palpalentry[entry_nr].pegreen := 0;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 51;
    palpalentry[entry_nr].peblue := 102;
    palpalentry[entry_nr].pegreen := 0;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 102;
    palpalentry[entry_nr].peblue := 102;
    palpalentry[entry_nr].pegreen := 0;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 153;
    palpalentry[entry_nr].peblue := 102;
    palpalentry[entry_nr].pegreen := 0;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 204;
    palpalentry[entry_nr].peblue := 102;
    palpalentry[entry_nr].pegreen := 0;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 255;
    palpalentry[entry_nr].peblue := 102;
    palpalentry[entry_nr].pegreen := 0;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 0;
    palpalentry[entry_nr].peblue := 102;
    palpalentry[entry_nr].pegreen := 51;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 51;
    palpalentry[entry_nr].peblue := 102;
    palpalentry[entry_nr].pegreen := 51;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 102;
    palpalentry[entry_nr].peblue := 102;
    palpalentry[entry_nr].pegreen := 51;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 153;
    palpalentry[entry_nr].peblue := 102;
    palpalentry[entry_nr].pegreen := 51;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 204;
    palpalentry[entry_nr].peblue := 102;
    palpalentry[entry_nr].pegreen := 51;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 255;
    palpalentry[entry_nr].peblue := 102;
    palpalentry[entry_nr].pegreen := 51;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 0;
    palpalentry[entry_nr].peblue := 102;
    palpalentry[entry_nr].pegreen := 102;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 51;
    palpalentry[entry_nr].peblue := 102;
    palpalentry[entry_nr].pegreen := 102;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 102;
    palpalentry[entry_nr].peblue := 102;
    palpalentry[entry_nr].pegreen := 102;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 153;
    palpalentry[entry_nr].peblue := 102;
    palpalentry[entry_nr].pegreen := 102;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 204;
    palpalentry[entry_nr].peblue := 102;
    palpalentry[entry_nr].pegreen := 102;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 255;
    palpalentry[entry_nr].peblue := 102;
    palpalentry[entry_nr].pegreen := 102;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 0;
    palpalentry[entry_nr].peblue := 102;
    palpalentry[entry_nr].pegreen := 153;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 51;
    palpalentry[entry_nr].peblue := 102;
    palpalentry[entry_nr].pegreen := 153;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 102;
    palpalentry[entry_nr].peblue := 102;
    palpalentry[entry_nr].pegreen := 153;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 153;
    palpalentry[entry_nr].peblue := 102;
    palpalentry[entry_nr].pegreen := 153;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 204;
    palpalentry[entry_nr].peblue := 102;
    palpalentry[entry_nr].pegreen := 153;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 255;
    palpalentry[entry_nr].peblue := 102;
    palpalentry[entry_nr].pegreen := 153;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 0;
    palpalentry[entry_nr].peblue := 102;
    palpalentry[entry_nr].pegreen := 204;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 51;
    palpalentry[entry_nr].peblue := 102;
    palpalentry[entry_nr].pegreen := 204;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 102;
    palpalentry[entry_nr].peblue := 102;
    palpalentry[entry_nr].pegreen := 204;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 153;
    palpalentry[entry_nr].peblue := 102;
    palpalentry[entry_nr].pegreen := 204;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 204;
    palpalentry[entry_nr].peblue := 102;
    palpalentry[entry_nr].pegreen := 204;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 255;
    palpalentry[entry_nr].peblue := 102;
    palpalentry[entry_nr].pegreen := 204;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 0;
    palpalentry[entry_nr].peblue := 102;
    palpalentry[entry_nr].pegreen := 255;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 51;
    palpalentry[entry_nr].peblue := 102;
    palpalentry[entry_nr].pegreen := 255;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 102;
    palpalentry[entry_nr].peblue := 102;
    palpalentry[entry_nr].pegreen := 255;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 153;
    palpalentry[entry_nr].peblue := 102;
    palpalentry[entry_nr].pegreen := 255;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 204;
    palpalentry[entry_nr].peblue := 102;
    palpalentry[entry_nr].pegreen := 255;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 255;
    palpalentry[entry_nr].peblue := 102;
    palpalentry[entry_nr].pegreen := 255;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 0;
    palpalentry[entry_nr].peblue := 153;
    palpalentry[entry_nr].pegreen := 0;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 51;
    palpalentry[entry_nr].peblue := 153;
    palpalentry[entry_nr].pegreen := 0;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 102;
    palpalentry[entry_nr].peblue := 153;
    palpalentry[entry_nr].pegreen := 0;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 153;
    palpalentry[entry_nr].peblue := 153;
    palpalentry[entry_nr].pegreen := 0;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 204;
    palpalentry[entry_nr].peblue := 153;
    palpalentry[entry_nr].pegreen := 0;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 255;
    palpalentry[entry_nr].peblue := 153;
    palpalentry[entry_nr].pegreen := 0;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 0;
    palpalentry[entry_nr].peblue := 153;
    palpalentry[entry_nr].pegreen := 51;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 51;
    palpalentry[entry_nr].peblue := 153;
    palpalentry[entry_nr].pegreen := 51;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 102;
    palpalentry[entry_nr].peblue := 153;
    palpalentry[entry_nr].pegreen := 51;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 153;
    palpalentry[entry_nr].peblue := 153;
    palpalentry[entry_nr].pegreen := 51;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 204;
    palpalentry[entry_nr].peblue := 153;
    palpalentry[entry_nr].pegreen := 51;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 255;
    palpalentry[entry_nr].peblue := 153;
    palpalentry[entry_nr].pegreen := 51;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 0;
    palpalentry[entry_nr].peblue := 153;
    palpalentry[entry_nr].pegreen := 102;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 51;
    palpalentry[entry_nr].peblue := 153;
    palpalentry[entry_nr].pegreen := 102;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 102;
    palpalentry[entry_nr].peblue := 153;
    palpalentry[entry_nr].pegreen := 102;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 153;
    palpalentry[entry_nr].peblue := 153;
    palpalentry[entry_nr].pegreen := 102;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 204;
    palpalentry[entry_nr].peblue := 153;
    palpalentry[entry_nr].pegreen := 102;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 255;
    palpalentry[entry_nr].peblue := 153;
    palpalentry[entry_nr].pegreen := 102;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 0;
    palpalentry[entry_nr].peblue := 153;
    palpalentry[entry_nr].pegreen := 153;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 51;
    palpalentry[entry_nr].peblue := 153;
    palpalentry[entry_nr].pegreen := 153;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 102;
    palpalentry[entry_nr].peblue := 153;
    palpalentry[entry_nr].pegreen := 153;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 153;
    palpalentry[entry_nr].peblue := 153;
    palpalentry[entry_nr].pegreen := 153;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 204;
    palpalentry[entry_nr].peblue := 153;
    palpalentry[entry_nr].pegreen := 153;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 255;
    palpalentry[entry_nr].peblue := 153;
    palpalentry[entry_nr].pegreen := 153;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 0;
    palpalentry[entry_nr].peblue := 153;
    palpalentry[entry_nr].pegreen := 204;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 51;
    palpalentry[entry_nr].peblue := 153;
    palpalentry[entry_nr].pegreen := 204;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 102;
    palpalentry[entry_nr].peblue := 153;
    palpalentry[entry_nr].pegreen := 204;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 153;
    palpalentry[entry_nr].peblue := 153;
    palpalentry[entry_nr].pegreen := 204;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 204;
    palpalentry[entry_nr].peblue := 153;
    palpalentry[entry_nr].pegreen := 204;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 255;
    palpalentry[entry_nr].peblue := 153;
    palpalentry[entry_nr].pegreen := 204;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 0;
    palpalentry[entry_nr].peblue := 153;
    palpalentry[entry_nr].pegreen := 255;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 51;
    palpalentry[entry_nr].peblue := 153;
    palpalentry[entry_nr].pegreen := 255;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 102;
    palpalentry[entry_nr].peblue := 153;
    palpalentry[entry_nr].pegreen := 255;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 153;
    palpalentry[entry_nr].peblue := 153;
    palpalentry[entry_nr].pegreen := 255;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 204;
    palpalentry[entry_nr].peblue := 153;
    palpalentry[entry_nr].pegreen := 255;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 255;
    palpalentry[entry_nr].peblue := 153;
    palpalentry[entry_nr].pegreen := 255;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 0;
    palpalentry[entry_nr].peblue := 204;
    palpalentry[entry_nr].pegreen := 0;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 51;
    palpalentry[entry_nr].peblue := 204;
    palpalentry[entry_nr].pegreen := 0;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 102;
    palpalentry[entry_nr].peblue := 204;
    palpalentry[entry_nr].pegreen := 0;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 153;
    palpalentry[entry_nr].peblue := 204;
    palpalentry[entry_nr].pegreen := 0;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 204;
    palpalentry[entry_nr].peblue := 204;
    palpalentry[entry_nr].pegreen := 0;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 255;
    palpalentry[entry_nr].peblue := 204;
    palpalentry[entry_nr].pegreen := 0;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 0;
    palpalentry[entry_nr].peblue := 204;
    palpalentry[entry_nr].pegreen := 51;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 51;
    palpalentry[entry_nr].peblue := 204;
    palpalentry[entry_nr].pegreen := 51;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 102;
    palpalentry[entry_nr].peblue := 204;
    palpalentry[entry_nr].pegreen := 51;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 153;
    palpalentry[entry_nr].peblue := 204;
    palpalentry[entry_nr].pegreen := 51;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 204;
    palpalentry[entry_nr].peblue := 204;
    palpalentry[entry_nr].pegreen := 51;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 255;
    palpalentry[entry_nr].peblue := 204;
    palpalentry[entry_nr].pegreen := 51;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 0;
    palpalentry[entry_nr].peblue := 204;
    palpalentry[entry_nr].pegreen := 102;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 51;
    palpalentry[entry_nr].peblue := 204;
    palpalentry[entry_nr].pegreen := 102;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 102;
    palpalentry[entry_nr].peblue := 204;
    palpalentry[entry_nr].pegreen := 102;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 153;
    palpalentry[entry_nr].peblue := 204;
    palpalentry[entry_nr].pegreen := 102;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 204;
    palpalentry[entry_nr].peblue := 204;
    palpalentry[entry_nr].pegreen := 102;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 255;
    palpalentry[entry_nr].peblue := 204;
    palpalentry[entry_nr].pegreen := 102;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 0;
    palpalentry[entry_nr].peblue := 204;
    palpalentry[entry_nr].pegreen := 153;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 51;
    palpalentry[entry_nr].peblue := 204;
    palpalentry[entry_nr].pegreen := 153;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 102;
    palpalentry[entry_nr].peblue := 204;
    palpalentry[entry_nr].pegreen := 153;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 153;
    palpalentry[entry_nr].peblue := 204;
    palpalentry[entry_nr].pegreen := 153;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 204;
    palpalentry[entry_nr].peblue := 204;
    palpalentry[entry_nr].pegreen := 153;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 255;
    palpalentry[entry_nr].peblue := 204;
    palpalentry[entry_nr].pegreen := 153;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 0;
    palpalentry[entry_nr].peblue := 204;
    palpalentry[entry_nr].pegreen := 204;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 51;
    palpalentry[entry_nr].peblue := 204;
    palpalentry[entry_nr].pegreen := 204;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 102;
    palpalentry[entry_nr].peblue := 204;
    palpalentry[entry_nr].pegreen := 204;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 153;
    palpalentry[entry_nr].peblue := 204;
    palpalentry[entry_nr].pegreen := 204;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 204;
    palpalentry[entry_nr].peblue := 204;
    palpalentry[entry_nr].pegreen := 204;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 255;
    palpalentry[entry_nr].peblue := 204;
    palpalentry[entry_nr].pegreen := 204;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 0;
    palpalentry[entry_nr].peblue := 204;
    palpalentry[entry_nr].pegreen := 255;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 51;
    palpalentry[entry_nr].peblue := 204;
    palpalentry[entry_nr].pegreen := 255;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 102;
    palpalentry[entry_nr].peblue := 204;
    palpalentry[entry_nr].pegreen := 255;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 153;
    palpalentry[entry_nr].peblue := 204;
    palpalentry[entry_nr].pegreen := 255;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 204;
    palpalentry[entry_nr].peblue := 204;
    palpalentry[entry_nr].pegreen := 255;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 255;
    palpalentry[entry_nr].peblue := 204;
    palpalentry[entry_nr].pegreen := 255;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 0;
    palpalentry[entry_nr].peblue := 255;
    palpalentry[entry_nr].pegreen := 0;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 51;
    palpalentry[entry_nr].peblue := 255;
    palpalentry[entry_nr].pegreen := 0;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 102;
    palpalentry[entry_nr].peblue := 255;
    palpalentry[entry_nr].pegreen := 0;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 153;
    palpalentry[entry_nr].peblue := 255;
    palpalentry[entry_nr].pegreen := 0;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 204;
    palpalentry[entry_nr].peblue := 255;
    palpalentry[entry_nr].pegreen := 0;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 255;
    palpalentry[entry_nr].peblue := 255;
    palpalentry[entry_nr].pegreen := 0;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 0;
    palpalentry[entry_nr].peblue := 255;
    palpalentry[entry_nr].pegreen := 51;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 51;
    palpalentry[entry_nr].peblue := 255;
    palpalentry[entry_nr].pegreen := 51;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 102;
    palpalentry[entry_nr].peblue := 255;
    palpalentry[entry_nr].pegreen := 51;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 153;
    palpalentry[entry_nr].peblue := 255;
    palpalentry[entry_nr].pegreen := 51;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 204;
    palpalentry[entry_nr].peblue := 255;
    palpalentry[entry_nr].pegreen := 51;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 255;
    palpalentry[entry_nr].peblue := 255;
    palpalentry[entry_nr].pegreen := 51;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 0;
    palpalentry[entry_nr].peblue := 255;
    palpalentry[entry_nr].pegreen := 102;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 51;
    palpalentry[entry_nr].peblue := 255;
    palpalentry[entry_nr].pegreen := 102;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 102;
    palpalentry[entry_nr].peblue := 255;
    palpalentry[entry_nr].pegreen := 102;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 153;
    palpalentry[entry_nr].peblue := 255;
    palpalentry[entry_nr].pegreen := 102;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 204;
    palpalentry[entry_nr].peblue := 255;
    palpalentry[entry_nr].pegreen := 102;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 255;
    palpalentry[entry_nr].peblue := 255;
    palpalentry[entry_nr].pegreen := 102;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 0;
    palpalentry[entry_nr].peblue := 255;
    palpalentry[entry_nr].pegreen := 153;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 51;
    palpalentry[entry_nr].peblue := 255;
    palpalentry[entry_nr].pegreen := 153;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 102;
    palpalentry[entry_nr].peblue := 255;
    palpalentry[entry_nr].pegreen := 153;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 153;
    palpalentry[entry_nr].peblue := 255;
    palpalentry[entry_nr].pegreen := 153;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 204;
    palpalentry[entry_nr].peblue := 255;
    palpalentry[entry_nr].pegreen := 153;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 255;
    palpalentry[entry_nr].peblue := 255;
    palpalentry[entry_nr].pegreen := 153;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 0;
    palpalentry[entry_nr].peblue := 255;
    palpalentry[entry_nr].pegreen := 204;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 51;
    palpalentry[entry_nr].peblue := 255;
    palpalentry[entry_nr].pegreen := 204;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 102;
    palpalentry[entry_nr].peblue := 255;
    palpalentry[entry_nr].pegreen := 204;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 153;
    palpalentry[entry_nr].peblue := 255;
    palpalentry[entry_nr].pegreen := 204;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 204;
    palpalentry[entry_nr].peblue := 255;
    palpalentry[entry_nr].pegreen := 204;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 255;
    palpalentry[entry_nr].peblue := 255;
    palpalentry[entry_nr].pegreen := 204;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 0;
    palpalentry[entry_nr].peblue := 255;
    palpalentry[entry_nr].pegreen := 255;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 51;
    palpalentry[entry_nr].peblue := 255;
    palpalentry[entry_nr].pegreen := 255;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 102;
    palpalentry[entry_nr].peblue := 255;
    palpalentry[entry_nr].pegreen := 255;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 153;
    palpalentry[entry_nr].peblue := 255;
    palpalentry[entry_nr].pegreen := 255;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 204;
    palpalentry[entry_nr].peblue := 255;
    palpalentry[entry_nr].pegreen := 255;
    inc(entry_nr);
    palpalentry[entry_nr].pered := 255;
    palpalentry[entry_nr].peblue := 255;
    palpalentry[entry_nr].pegreen := 255;
    inc(entry_nr);
    for i := entry_nr to 255 do
    begin
      palpalentry[i].pered := 0;
      palpalentry[i].peblue := 0;
      palpalentry[i].pegreen := 0;
    end;
  end;
end;

procedure TGEdit.Schieber(Schiebertyp: Integer);{&CK18e: neue Prozedur}
var 
  TNeu: PSchieber;
  pos1, Pos2: TPoint;
begin{Schieber}
  loesche_markierungen;
  pos1.x := 150;
  pos1.y := 50;
  if Schiebertyp = id_schieber then pos2.x := 300
  else pos2.x := 230;
  pos2.y := 107;
  Tneu := New(PSchieber, Init(Pos1, pos2, linienfarbe, fuellfarbe, True, Schiebertyp, self, True));
  if Tneu^.eigenschaften(self) then liste^.insert(Tneu)
  else dispose(Tneu, done);
  Paint_Akt_Schieber := NIL;{&CK27:neue Zeile}
  if windowsversion = 32 then {&CK24: Invalidaterect verschoben und nur noch bei Windows 95}
    neu_zeichnen;{invalidaterect(handle,nil,true);}
  updatewindow(handle);
  neu := tneu;
  if animationselementeuebersichtform.showing then animationselementeuebersichtform.Update;
end;{Schieber}

procedure Tgedit.pmEigenschaftenClick(Sender: TObject);
var 
  tempElement: pelement;
begin
  if neu <> NIL then
  begin
    if neu.typ < ed_ausgabe then
    begin
			pelement(neu).element_kopieren(tempElement);
			tempElement.Ebene := neu.Ebene;
      tempElement.Name := pelement(neu).Name;
    end;
		if neu^.eigenschaften(self) then
		begin
			if neu.typ < ed_ausgabe then dispose(tempElement, done);
			neu_zeichnen;
		end
		else if neu.typ < ed_ausgabe then
		begin
			tempElement.s_markiert := neu.s_markiert;
			tempElement.e_markiert := neu.e_markiert;
			if neu.typ = ed_vektor_reihe then pvektor_reihe(tempElement).es_markiert := pvektor_reihe(neu).es_markiert;
			dispose(neu, done);
			liste.items[liste.indexof(neu)] := tempElement;
			neu := tempElement;
			neu.Skalierung_festlegen;
			neu.aktualisiereSkalen(liste);
			neu_zeichnen;
    end;
    if animationselementeuebersichtform.showing then animationselementeuebersichtform.Update;
  end;
end;

procedure Tgedit.popelementePopup(Sender: TObject);
var
	Zaehler, Markierte_Elemente: integer;
  MenuItem: TMenuItem;
begin
	Markierte_Elemente := Zaehle_Markierte_Elemente;
  if Markierte_Elemente <> 0 then
  begin
    case neu^.typ of
      ed_grossanzeige, ed_schieber, ed_graph, ed_zeigerinstrument, ed_balken: pmstempeln.Visible := False;
      else pmstempeln.Visible := True;
		end;
		pmEigenschaften.Enabled := Markierte_Elemente = 1;
		pmGanznachhinten.Enabled := (liste.indexof(neu) > 0) and (Markierte_Elemente = 1);
		pmNachhinten.Enabled := pmGanznachhinten.Enabled;
		pmGanzNachvorne.Enabled := (liste.indexof(neu) < liste.Count - 1) and (Markierte_Elemente = 1);
		pmNachVorne.Enabled := pmGanznachvorne.Enabled;
    pmStempeln.Enabled :=  Markierte_Elemente = 1;
    pmstempeln.Checked := neu^.stempeln;
    pmVerschiebenZuEbene.Clear;
    pmVerschiebenZuEbene.Enabled := Ebenen.Count > 1;
    for Zaehler := 0 to Ebenen.Count - 1 do
    begin
      MenuItem := TMenuItem.Create(self);
      MenuItem.Tag := Zaehler;
      MenuItem.Caption := '&' + Stri(Zaehler + 1) + ': ' + Trim(PEbene(Ebenen.Items[Zaehler]).Daten.Name);
      if Markierte_Elemente = 1 then
      begin
        MenuItem.Checked := Zaehler = Neu.Ebene;
        MenuItem.Enabled := not (Zaehler = Neu.Ebene);
			end;
      MenuItem.OnClick := pmVerschiebenZuEbeneClick;
      pmVerschiebenZuEbene.Insert(Zaehler, MenuItem);
    end;
  end;
end;

procedure Tgedit.FormDblClick(Sender: TObject);
var
	ft: Longint;
  dc, scr: hdc;
  tempElement: pelement;
  function teste_position(Teil: Pelement): Boolean;
  begin
		if not PEbene(Ebenen.Items[Teil.Ebene]).Daten.Sichtbar then
    begin
    	teste_position := false;
    	exit;
    end;
		if zwischenspeichern then
		{&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
		begin
			scr := GetDC(handle);{&SB1: In Animationsspeicher malen}
			dc := animations_dc;
		end
		else dc := getdc(handle);

		teste_position := False;
		if aendern then teste_position := (255 > teil^.punkt_innerhalb(DC, Position_1))
		else if teil^.typ > ed_ausgabe then teste_position := (255 > teil^.punkt_innerhalb(DC, Position_1));

		if zwischenspeichern then
		{&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
		begin
			(*					zeichne_zwischenspeicher(scr,animations_dc); {&SB1: Animationsspeicher auf Bildschirm kopieren}*)
			releaseDC(handle, scr)
		end
		else releasedc(handle, dc);
	end;
begin
	if not pakmaform.entwicklungsmodus then exit;
	if aendern_gr and (pakmaform.sperre_eingaben = sekeine) then
	begin
		werkzeug := ed_zeiger;
(*		if liste^.count<>0 then
		begin
			ft:=liste^.count-1;
			neu:=nil;
			repeat
				if teste_position(liste^.items^[ft]) then neu:=liste^.items^[ft];
				dec(ft);
			until (neu<>nil) or (ft=-1);
		end
		else neu:=nil;*)

		if neu <> NIL then
		begin
			for ft := 0 to Liste.Count - 1 do if PElement(Liste.Items[ft]) <> Neu then PElement(Liste.Items[ft]).Markiert := False;
			if neu.typ < ed_ausgabe then
			begin
				pelement(neu).element_kopieren(tempElement);
				tempElement.Ebene := neu.Ebene;
				tempElement.Name := pelement(neu).Name;
			end;
			if neu^.eigenschaften(self) then
			begin
				if neu.typ < ed_ausgabe then dispose(tempElement, done);
				neu_zeichnen;
			end
			else if neu.typ < ed_ausgabe then
			begin
				tempElement.s_markiert := neu.s_markiert;
				tempElement.e_markiert := neu.e_markiert;
				if neu.typ = ed_vektor_reihe then pvektor_reihe(tempElement).es_markiert := pvektor_reihe(neu).es_markiert;
				dispose(neu, done);
				liste.items[liste.indexof(neu)] := tempElement;
				neu := tempElement;
				neu.Skalierung_festlegen;
				neu.aktualisiereSkalen(liste);
				neu_zeichnen;
			end;
			if animationselementeuebersichtform.showing then animationselementeuebersichtform.Update;
		end
		else optionen_diag;
		ignoreclick := True;
  end;
end;

procedure Tgedit.pmStempelnClick(Sender: TObject);
var
	Zaehler: integer;
begin
	if Neu <> NIL then Neu.stempeln := not pmstempeln.Checked;
  neu_zeichnen;
  if animationselementeuebersichtform.showing then animationselementeuebersichtform.selectelement;
end;

procedure TGEdit.Repaint(var msg: tmessage);
begin
  if not zeichnen then zeichnen := True
	else if not zwischenspeichern then
  {&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
  begin
    invalidaterect(handle, NIL, True);
    updatewindow(handle);
  end;
  startvorbereitung;
end;

procedure TGedit.startvorbereitung;
var
  scr: hdc;
	info: tpaintstruct;
  pz: Integer;
  procedure graf_running(teil: pelement);
  begin
    if teil^.typ = ed_graph then
    begin
      pgrafenfenster(teil)^.running := False;
			pgrafenfenster(teil)^.First := True;
			pgrafenfenster(teil)^.GetVarData;
    end;
  end;
	procedure zeichne_element(teil: pelement);
  begin
		if not PEbene(Ebenen.Items[Teil.Ebene]).Daten.Sichtbar then exit;
    if teil^.typ = ed_schieber then
		begin
      {teil^.zeichnen(scr);}
      teil^.zeichnen(animations_dc);
    end
		else if teil^.typ = ed_graph then teil^.zeichnen(hintergrund_dc)
    else
    begin
      teil^.neustartpos := teil^.startpos;{Neue Koordinaten sichern}
      teil^.neuendpos := teil^.endpos;
      teil^.startpos := teil^.puffer_start;{alte Koordinaten aufnehmen}
      teil^.endpos := teil^.puffer_end;
			teil^.startpos := teil^.neustartpos;{Neue Koordinaten aufnehmen} {&SB1: neue Variablen}
			teil^.endpos := teil^.neuendpos;
			if (teil.in_hintergrund_zeichnen{or (teil^.Stempeln and stempel_ein_glob)}) and
				(teil^.typ <= ed_ausgabe) then teil^.zeichnen(hintergrund_dc);{&SB1: feste Elemente in Hintergrundspeicher zeichnen}
		end;
	end;
begin
	for pz := 0 to liste^.Count - 1 do if Pelement(liste^.items^[pz]).Typ = ed_Video then
	begin
		PVideo(liste^.items^[pz]).VideoCounter := PVideo(liste^.items^[pz]).StartFrame;
		PVideo(liste^.items^[pz]).VideoIntervall := 1;
		PVideo(liste^.items^[pz]).cVideo.Seek(PVideo(liste^.items^[pz]).StartFrame);
	end;
	if zwischenspeichern then
	begin
		scr := getdc(handle);
		setbkmode(scr, transparent);
{    redraw(false);
		paint(scr,info);}
		if not nicht_paint then loesche_zwischenspeicherbild(hintergrund_canvas, True);
		{&SB1: Hintergrundspeicher auf Projektstart vorbereiten}
		for pz := 0 to liste^.Count - 1 do if pelement(liste^.items[pz]).typ=ed_vektor_reihe then pelement(liste^.items[pz])^.get_pos;
		if not nicht_paint then for pz := 0 to liste^.Count - 1 do graf_running(pelement(liste^.items[pz]));
    for pz := 0 to liste^.Count - 1 do zeichne_element(pelement(liste^.items[pz]));
    if not nicht_paint then for pz := 0 to liste^.Count - 1 do graf_running(pelement(liste^.items[pz]));
    {    zeichne_zwischenspeicher(scr,hintergrund_dc);}
    releasedc(handle, scr);
  end;
end;

procedure TGEdit.start;
var 
  elem: PElement;
  pz: Integer;

begin{TGEdit.Start}
	if not (aendern) then {Positionen m¸ssen erst noch zur¸ckgesetzt werden}
		resetpos;
	Loesche_markierungen;

	if not zwischenspeichern then InvalidateRect(handle, NIL, True);
	{&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}

	GetVariabData;
	if not zwischenspeichern then neu_zeichnen;
//  UpdateRange;{&CK8b: Diese Zeile eingefÅgt, da sonst die in
//								 GetVariabData neu eingelesene Varliste nicht wirksam wird.}

	varliste^.wert[0] := 0;{&SB126: ge‰ndert}

	UpdateWindow(handle);

	for pz := 0 to liste^.Count - 1 do
	begin
(*     if pelement(liste^.items[pz]).typ=ed_vektor_reihe then
		 begin
			 pelement(liste^.items[pz]).element_kopieren(elem);
			 elem.name:=pelement(liste^.items[pz]).name;
			 elem.markiert:=false;
			 dispose(pelement(liste^.items[pz]),done);
			 liste.items[liste.indexof(liste^.items[pz])]:=elem;
			 liste^.items[pz]:=elem;
		 end;*)
		pelement(liste^.items[pz])^.zeigerinit;
	end;
	referenzen_aktualisieren;

	for pz := 0 to liste^.Count - 1 do pelement(liste^.items[pz])^.ausgabeinit;

	{  liste^.foreach(@aktuell);} {Zeigerinit wird f¸r jedes Element aufgerufen}
	{  liste^.foreach(@Skalierung_festlegen1);   }

	for pz := 0 to liste^.Count - 1 do pelement(liste^.items[pz]).skalierung_festlegen;
	for pz := 0 to liste^.Count - 1 do pelement(liste^.items[pz]).Polarskalierung_festlegen;	
	for pz := 0 to liste^.Count - 1 do if pelement(liste^.items[pz]).Typ = ed_Skala then PSkala(liste^.items[pz]).BerechneSkala;
	{%PK Initialisierung zum Stempeln}
{  stempel_ein:=true;
	Stempelschritt:=10;}

	if zwischenspeichern then stempel_zaehler := 0
	else stempel_zaehler := -1;{&SB56: ge‰ndert}
end;

procedure TGEdit.GetVariabData;
var
  Source: textfile;
  err,
  c: Integer;
  line: shortstring;
  str: array[0..entry] of Char;
begin
  assignfile(Source, range_wrkfile);
  {$I-} reset(Source);{$I+}
  if ioresult = 0 then
  begin
    readln(Source, line);
    c := 0;
    while not EOF(Source) do
    begin
      readln(Source, line);
      INC(c);
      varname := trim(COPY(line, 1,entry));

      varliste^.Name[c] := varname;{&SB126: ge‰ndert}

      StrPCopy(str, COPY(line, 1,entry));

      val(trim(COPY(line, 2 * entry + 1,entry)), varliste^.min[c], err);{&SB126: ge‰ndert}
      val(trim(COPY(line, 3 * entry + 1,entry)), varliste^.max[c], err);
    end;
    maxvar := c;
    closefile(Source);
  end;
end;

procedure TGEdit.UpdateRange;
var
	pz: Integer;
begin
	if Liste = NIL then exit;
	for pz := 0 to liste^.Count - 1 do
	begin
		if pelement(liste^.items[pz])^.typ > ed_ausgabe then pelement(liste^.items[pz])^.ausgabeinit;
		if pelement(liste^.items[pz])^.typ = ed_graph then
		begin
//			pgrafenfenster(liste^.items[pz])^.GetVarData;
			pgrafenfenster(liste^.items[pz])^.grafen_einrichten;
      pgrafenfenster(liste^.items[pz])^.update_chart(Hintergrund_DC, true);
		end;
	end;
	for pz := 0 to liste.Count - 1 do PElement(liste.items[pz]).Skalierung_festlegen;
  neu_zeichnen;
end;

procedure TGEdit.referenzen_aktualisieren;
var 
	pz: Integer;
begin
  for pz := 0 to liste^.Count - 1 do pelement(liste^.items[pz])^.mitbeweg;
  for pz := 0 to liste^.Count - 1 do pelement(liste^.items[pz])^.setze_referenz(liste);
end;

procedure TGEdit.OutGetMessung;
var 
  DC, scr: HDC;
  pz: Integer;
  procedure anzahl_best(teil: pelement);
  begin
    teil^.Anzahl_bestimmen;
  end;
  procedure anzahl_best2(teil: pelement);
  begin
    teil^.Anzahl_bestimmen2;
  end;
  procedure absolut_berechnen(teil: pelement);
  begin
    teil^.berechne_absolut;
  end;
  procedure referenziert_berechnen(teil: pelement);
  begin
    teil^.berechne_referenziert;
  end;
  procedure mitbewegen_berechnen(teil: pelement);
  begin
    teil^.berechne_mitlaufen;
  end;
  procedure gpos(teil: pelement);
  begin
    teil^.get_pos;
  end;
	procedure neueposition_hintergrund(teil: pelement);
  begin
    {%PK 34 Bedingung eingef¸gt , um Graphen vorher zeichnen zu kˆnnen}
		if not PEbene(Ebenen.Items[Teil.Ebene]).Daten.Sichtbar then exit;
    if teil^.typ = ed_graph then teil^.zeichne_animation(hintergrund_dc)
    else
    begin
      teil^.neustartpos := teil^.startpos;{Neue Koordinaten sichern}
      teil^.neuendpos := teil^.endpos;
      teil^.startpos := teil^.puffer_start;{alte Koordinaten aufnehmen}
      teil^.endpos := teil^.puffer_end;
      if (teil^.typ <> ed_schieber) and not teil.in_hintergrund_zeichnen then
      begin
        teil^.startpos := teil^.neustartpos;{Neue Koordinaten aufnehmen} {&SB1: neue Variablen}
        teil^.endpos := teil^.neuendpos;
        if (teil^.Stempeln and stempel_ein_glob) then teil^.zeichnen(hintergrund_dc);
      end;
    end;
  end;
  procedure neueposition_animation(teil: pelement);
  begin
		if not PEbene(Ebenen.Items[Teil.Ebene]).Daten.Sichtbar then exit;
    {%PK 34 Bedingung eingef¸gt , um Graphen vorher zeichnen zu kˆnnen}
		if teil^.typ in [ed_pfeil, ed_pfeilNeu] then teil^.zeichne_animation(animations_dc)
    else if teil^.typ <> ed_graph then
    begin
      if not teil.in_hintergrund_zeichnen or (teil^.typ = ed_schieber) then
      begin
				teil^.startpos := teil^.neustartpos;{Neue Koordinaten aufnehmen} {&SB1: neue Variablen}
        teil^.endpos := teil^.neuendpos;
        (*if not (teil^.Stempeln and stempel_ein_glob) or (teil^.typ=ed_schieber) then *)teil^.zeichnen(animations_dc);
      end
      else if (teil^.s_s^.st.typ = fixiert) and (teil^.e_s^.st.typ = fixiert) and (teil^.typ > ed_ausgabe) then
      begin
        teil^.startpos := teil^.neustartpos;{Neue Koordinaten aufnehmen} {&SB1: neue Variablen}
        teil^.endpos := teil^.neuendpos;
        teil^.zeichnen(animations_dc);
      end;
    end;
  end;
  {%PK 34 Neue Procedure, um Graphen vorher zeichnen zu kˆnnen}
  procedure neueposition_schnell(teil: pelement);
  begin
    {%PK 34 Bedingung eingef¸gt , um Graphen vorher zeichnen zu kˆnnen}
    {          if teil^.typ < ed_ausgabe THEN    }
    teil^.zeichne_animation(dc);
  end;
  {%PK 34 Neue Procedure, um Graphen vorher zeichnen zu kˆnnen}
  procedure neueposition_Graphen_schnell(teil: pelement);
  begin
    if teil^.typ > ed_ausgabe then teil^.zeichne_animation(DC);
  end;
begin
  nicht_paint := True;
  if not ((windowstate = wsminimized) or ((windowstate = wsnormal) and (Height = 0))) then
  begin
		if not zwischenspeichern then
		begin
			dc := getdc(handle);
			setbkmode(dc, opaque);
		end;

		for pz := 0 to liste^.Count - 1 do pelement(liste.items[pz]).set_puffer;
		{    liste^.foreach(@neueposition_Graphen);}
		for pz := 0 to liste^.Count - 1 do absolut_berechnen(pelement(liste^.items[pz]));
		for pz := 0 to liste^.Count - 1 do referenziert_berechnen(pelement(liste^.items[pz]));
		for pz := 0 to liste^.Count - 1 do mitbewegen_berechnen(pelement(liste^.items[pz]));
		for pz := 0 to liste^.Count - 1 do pelement(liste^.items[pz]).selbstbezug_berechnen;
		{    liste^.foreach(@Anzahl_best);}
		for pz := 0 to liste^.Count - 1 do if pelement(liste^.items[pz]).typ=ed_vektor_reihe then gpos(pelement(liste^.items[pz]));

		if stempel_zaehler = 0 then stempel_ein_glob := Stempel_ein
		else stempel_ein_glob := False;
		stempel_zaehler := stempel_zaehler + 1;
		if stempel_zaehler >= stempelschritt then stempel_zaehler := 0;

		if zwischenspeichern then {&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
			for pz := 0 to liste^.Count - 1 do neueposition_hintergrund(pelement(liste^.items[pz]))
		else for pz := 0 to liste^.Count - 1 do neueposition_schnell(pelement(liste^.items[pz]));

		{    liste^.foreach(@Anzahl_best2);}

		if zwischenspeichern then
		{&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
		begin
			zeichne_zwischenspeicher(animations_DC, hintergrund_DC);{&SB1: Hintergrundspeicher in Animationsspeicher kopieren}
			ZeichneVideos(True);
			for pz := 0 to liste^.Count - 1 do neueposition_animation(pelement(liste^.items[pz]));
			zeichne_zwischenspeicher(canvas, animations_canvas);{&SB1: Animationsspeicher auf Bildschirm kopieren}
			//			releaseDC(handle,scr);
		end
		else releasedc(handle, dc);
	end;
end;

procedure Tgedit.pmNachvorneClick(Sender: TObject);
var
	kopie: PElement;
	ausschneid,
	save_index_s,
	save_index_e,
  save_index_es: Integer;
  pz: Integer;
begin{NachVorne}
  kopie := ElementKopie(neu);
	if kopie <> NIL then
  begin
    kopie.Name := neu.Name;
		Kopie.Ebene := Neu.Ebene;
    if kopie^.typ = ed_Schieber then
    begin
			pschieber(kopie)^.s_schieber := tscrollvar.Create(pakmaform);
			pschieber(kopie)^.s_schieber.Init(self, pschieber(kopie), 4111, pschieber(kopie).sx, pschieber(kopie).sy, pschieber(kopie).sw, pschieber(kopie).sh,
        pschieber(kopie).eigen.horizontal, pschieber(kopie).eigen.schiebertyp);
      pschieber(kopie)^.s_schieber.parent := self;
			pschieber(kopie)^.s_schieber.min := pschieber(kopie)^.s_schieber_min;
			pschieber(kopie)^.s_schieber.max := pschieber(kopie)^.s_schieber_max;
			pschieber(kopie)^.s_schieber.position := pschieber(kopie)^.s_schieber_position;
		end;
		save_index_s := -1;
		save_index_e := -1;
		save_index_es := -1;
		ausschneid := liste^.indexof(Neu);
		//    neu^.Element_kopie_1(ausschneid,save_index_s,save_index_e,save_index_es);

		liste^.Free(Neu);
		for pz := 0 to liste^.Count - 1 do
		begin
			pelement(liste^.items[pz]).pruefe_aenderung(ausschneid, -2);
			pelement(liste^.items[pz]).pruefe_aenderung_nh(ausschneid + 1, ausschneid);
			pelement(liste^.items[pz]).pruefe_aenderung(-2, ausschneid + 1);
		end;

		//	kopie^.Element_kopie_2(save_index_s,save_index_e,save_index_es);
		liste^.AtInsert(ausschneid + 1, kopie);

		kopie.pruefe_aenderung(ausschneid, -2);
		kopie.pruefe_aenderung_nh(ausschneid + 1, ausschneid);
		kopie.pruefe_aenderung(-2, ausschneid + 1);
		neu := kopie;

		neu_zeichnen;
		if animationselementeuebersichtform.showing then animationselementeuebersichtform.Update;
		updatemenu(False);
	end;
end;

procedure Tgedit.pmNachhintenClick(Sender: TObject);
var
	kopie: PElement;
	ausschneid: Integer;
	save_index_s,
	save_index_e,
	save_index_es: Integer;
	pz: Integer;
begin{NachHinten}
	kopie := ElementKopie(neu);
	if kopie <> NIL then
	begin
		kopie.Name := neu.Name;
		Kopie.Ebene := Neu.Ebene;
		if kopie^.typ = ed_Schieber then
		begin
			pschieber(kopie)^.s_schieber := tscrollvar.Create(pakmaform);
			pschieber(kopie)^.s_schieber.Init(self, pschieber(kopie), 4111, pschieber(kopie).sx, pschieber(kopie).sy, pschieber(kopie).sw, pschieber(kopie).sh,
				pschieber(kopie).eigen.horizontal, pschieber(kopie).eigen.schiebertyp);
			pschieber(kopie)^.s_schieber.parent := self;
			pschieber(kopie)^.s_schieber.min := pschieber(kopie)^.s_schieber_min;
			pschieber(kopie)^.s_schieber.max := pschieber(kopie)^.s_schieber_max;
			pschieber(kopie)^.s_schieber.position := pschieber(kopie)^.s_schieber_position;
		end;
		ausschneid := Liste^.indexof(neu);
		save_index_s := -1;
		save_index_e := -1;
		save_index_es := -1;
		//  neu^.Element_kopie_3(ausschneid,save_index_s,save_index_e,save_index_es);
		liste^.Free(Neu);
		for pz := 0 to liste^.Count - 1 do
		begin
			pelement(liste^.items[pz]).pruefe_aenderung_nh(ausschneid, -2);
			pelement(liste^.items[pz]).pruefe_aenderung(ausschneid - 1, ausschneid);
			pelement(liste^.items[pz]).pruefe_aenderung_nh(-2, ausschneid - 1);
		end;
		liste^.atInsert(ausschneid - 1, kopie);
		//	kopie^.Element_kopie_2(save_index_s,save_index_e,save_index_es);

		kopie.pruefe_aenderung_nh(ausschneid, -2);
		kopie.pruefe_aenderung(ausschneid - 1, ausschneid);
		kopie.pruefe_aenderung_nh(-2, ausschneid - 1);
		neu := kopie;

		neu_zeichnen;
		if animationselementeuebersichtform.showing then animationselementeuebersichtform.Update;
		updatemenu(False);
	end;
end;

function TGedit.ElementKopie(PEl: PElement): PElement;
var
	temp: PElement;
begin{ElementKopie}
	temp := NIL;
	PEl^.Element_Kopieren(temp);
	ElementKopie := temp;
end;{ElementKopie}

procedure TGedit.optionen_diag;
var
	alt_aendern_gr: Boolean;
	alt_titel, alt_bild_datei: String;
	alt_windowstate: twindowstate;
	alt_breite, alt_hoehe, alt_bild_x, alt_bild_y, alt_bild_status, alt_bild_typ, alt_bild_datum: Longint;
begin
	d_ausgabefenster.nicht_update := True;
	d_ausgabefenster.eid_fenster_titel.Text := titel;
	alt_titel := titel;
	case windowstate of
		wsmaximized: d_ausgabefenster.rid_fenster_maximiert.Checked := True;
		wsminimized: d_ausgabefenster.rid_fenster_minimiert.Checked := True;
		wsnormal: d_ausgabefenster.rid_fenster_individuell.Checked := True;
	end;
	alt_windowstate := windowstate;
	d_ausgabefenster.eid_fenster_breite.Value := Width;
	alt_breite := Width;
	d_ausgabefenster.eid_fenster_hoehe.Value := Height;
	alt_hoehe := Height;
	d_ausgabefenster.cid_bild_sichtbar.Checked := bild_status = id_bild_an;
	d_ausgabefenster.cid_bild_sichtbar.Enabled := bild_status <> id_bild_keines;
	alt_bild_status := bild_status;
	d_ausgabefenster.eid_bild_x.Text := stri(bild_x);
	alt_bild_x := bild_x;
	d_ausgabefenster.eid_bild_y.Text := stri(bild_y);
	alt_bild_y := bild_y;
	d_ausgabefenster.eid_bild_x.Enabled := bild_status <> id_bild_keines;
	d_ausgabefenster.eid_bild_y.Enabled := bild_status <> id_bild_keines;
	d_ausgabefenster.bid_bild_loeschen.Enabled := bild_status <> id_bild_keines;
  d_ausgabefenster.bid_bild_exportieren.Enabled := bild_status <> id_bild_keines;
  if fileexists(td + '\bild' + stri(ausgabe_nr) + '.tmp') then datei_kopieren(td + '\bild' + stri(ausgabe_nr) + '.tmp', td + '\bild' + stri(ausgabe_nr) + '.tm_');
	alt_bild_typ := bild_typ;
  alt_bild_datei := bild_datei;
	alt_bild_datum := bild_datum;

	d_ausgabefenster.nicht_update := False;
	if d_ausgabefenster.showmodal = id_ok then
	begin
		glob_changed := True;
		if animationselementeuebersichtform.showing then animationselementeuebersichtform.Update;
	end
	else
	begin
		titel := alt_titel;
    SetzeTitel;
    Width := alt_breite;
		Height := alt_hoehe;
    windowstate := alt_windowstate;
		bild_x := alt_bild_x;
    bild_y := alt_bild_y;
		bild_status := alt_bild_status;
    if fileexists(td + '\bild' + stri(ausgabe_nr) + '.tm_') then
    begin
      datei_kopieren(td + '\bild' + stri(ausgabe_nr) + '.tm_', td + '\bild' + stri(ausgabe_nr) + '.tmp');
			datei_loeschen(td + '\bild' + stri(ausgabe_nr) + '.tm_');
			bild_bitmap := tbitmap.Create;
      entkomprimiere(td + '\bild' + stri(ausgabe_nr) + '.tmp', td + '\bild' + stri(ausgabe_nr) + '.bmp');
			bild_bitmap.loadfromfile(td + '\bild' + stri(ausgabe_nr) + '.bmp');
			bild_bitmap.PixelFormat := pf32bit;
      datei_loeschen(td + '\bild' + stri(ausgabe_nr) + '.bmp');
      bild_typ := alt_bild_typ;
      bild_datei := alt_bild_datei;
      bild_datum := alt_bild_datum;
		end
    else
    begin
      datei_loeschen(td + '\bild' + stri(ausgabe_nr) + '.tmp');
      hintergrundbild_entfernen;
		end;

		alt_aendern_gr := aendern_gr;
		aendern_gr := True;
		formresize(self);
		aendern_gr := alt_aendern_gr;
		neu_zeichnen;
	end;
end;

procedure TGEdit.col_lschwarz;
begin
	linienfarbe := f_schwarz;
	updatemenu(True);
	{&SB110: ge‰ndert};
	redraw(True);{&SB1: neu}
end;

procedure TGEdit.col_lweiss;
begin
  linienfarbe := f_weiss;
  updatemenu(True);
  {&SB110: ge‰ndert};
	redraw(True);{&SB1: neu}
end;

procedure TGEdit.col_lblau;
begin
  linienfarbe := f_blau;
  updatemenu(True);
  {&SB110: ge‰ndert};
  redraw(True);{&SB1: neu}
end;

procedure TGEdit.col_lrot;
begin
  linienfarbe := f_rot;
  updatemenu(True);
  {&SB110: ge‰ndert};
  redraw(True);{&SB1: neu}
end;

procedure TGEdit.col_lgruen;
begin
  linienfarbe := f_gruen;
  updatemenu(True);
  {&SB110: ge‰ndert};
  redraw(True);{&SB1: neu}
end;

procedure TGEdit.col_lgelb;
begin
  linienfarbe := f_gelb;
  updatemenu(True);
  {&SB110: ge‰ndert};
  redraw(True);{&SB1: neu}
end;

procedure TGEdit.col_ltuerkis;
begin
  linienfarbe := f_tuerkis;
  updatemenu(True);
  {&SB110: ge‰ndert};
  redraw(True);{&SB1: neu}
end;

procedure TGEdit.col_lviolett;
begin
  linienfarbe := f_violett;
  updatemenu(True);
  {&SB110: ge‰ndert};
  redraw(True);{&SB1: neu}
end;

procedure TGEdit.col_fkeine;{&SB102: neu}
begin
  fuellfarbe := f_keine;
  updatemenu(True);
  {&SB110: ge‰ndert};
  redraw(True);
end;

procedure TGEdit.col_fschwarz;
begin
  fuellfarbe := f_schwarz;
  updatemenu(True);
  {&SB110: ge‰ndert};
  redraw(True);{&SB1: neu}
end;

procedure TGEdit.col_fweiss;
begin
  fuellfarbe := f_weiss;
  updatemenu(True);
  {&SB110: ge‰ndert};
  redraw(True);{&SB1: neu}
end;

procedure TGEdit.col_fblau;
begin
  fuellfarbe := f_blau;
  updatemenu(True);
  {&SB110: ge‰ndert};
  redraw(True);{&SB1: neu}
end;

procedure TGEdit.col_frot;
begin
  fuellfarbe := f_rot;
  updatemenu(True);
  {&SB110: ge‰ndert};
  redraw(True);{&SB1: neu}
end;

procedure TGEdit.col_fgruen;
begin
  fuellfarbe := f_gruen;
  updatemenu(True);
  {&SB110: ge‰ndert};
  redraw(True);{&SB1: neu}
end;

procedure TGEdit.col_fgelb;
begin
  fuellfarbe := f_gelb;
	updatemenu(True);
  {&SB110: ge‰ndert};
  redraw(True);{&SB1: neu}
end;

procedure TGEdit.col_ftuerkis;
begin
  fuellfarbe := f_tuerkis;
  updatemenu(True);
  {&SB110: ge‰ndert};
  redraw(True);{&SB1: neu}
end;

procedure TGEdit.col_fviolett;
begin
  fuellfarbe := f_violett;
  updatemenu(True);
  {&SB110: ge‰ndert};
  redraw(True);{&SB1: neu}
end;

procedure TGEdit.dicke0;{&SB102: neu}
begin
  liniendicke := 0;
  aktuell_liniendicke := liniendicke;
  updatemenu(True);
  {&SB110: ge‰ndert};
  redraw(True);
end;

procedure TGEdit.dicke1;{&SB102: neu}
begin
  liniendicke := 1;
  aktuell_liniendicke := liniendicke;
	updatemenu(True);
  {&SB110: ge‰ndert};
  redraw(True);
end;

procedure TGEdit.dicke2;{&SB102: neu}
begin
  liniendicke := 2;
  aktuell_liniendicke := liniendicke;
  updatemenu(True);
  {&SB110: ge‰ndert};
  redraw(True);
end;

procedure TGEdit.dicke3;{&SB102: neu}
begin
  liniendicke := 3;
  aktuell_liniendicke := liniendicke;
  updatemenu(True);
  {&SB110: ge‰ndert};
  redraw(True);
end;

procedure TGEdit.dicke4;{&SB102: neu}
begin
  liniendicke := 4;
  aktuell_liniendicke := liniendicke;
  updatemenu(True);
  {&SB110: ge‰ndert};
  redraw(True);
end;

procedure TGEdit.art_solid;{&SB102: neu}
begin
	linienmuster := ps_solid;
  aktuell_linienmuster := linienmuster;
  updatemenu(True);
  {&SB110: ge‰ndert};
  redraw(True);
end;

procedure TGEdit.art_dash;{&SB102: neu}
begin
  linienmuster := ps_dash;
  aktuell_linienmuster := linienmuster;
  updatemenu(True);
  {&SB110: ge‰ndert};
  redraw(True);
end;

procedure TGEdit.art_dot;{&SB102: neu}
begin
  linienmuster := ps_dot;
  aktuell_linienmuster := linienmuster;
  updatemenu(True);
  {&SB110: ge‰ndert};
  redraw(True);
end;

procedure TGEdit.art_dashdot;{&SB102: neu}
begin
  linienmuster := ps_dashdot;
  aktuell_linienmuster := linienmuster;
  updatemenu(True);
  {&SB110: ge‰ndert};
  redraw(True);
end;

procedure TGEdit.art_dashdotdot;{&SB102: neu}
begin
  linienmuster := ps_dashdotdot;
  aktuell_linienmuster := linienmuster;
  updatemenu(True);
  {&SB110: ge‰ndert};
  redraw(True);
end;

function TGEdit.zaehle_marken: Integer;
var
  i, pz: Integer;
begin{zaehle_marken}
  if closeall or projekt_laedt_gerade or (Liste = NIL) then zaehle_marken := 0
  else
  begin
    i := 0;
    for pz := 0 to liste^.Count - 1 do if pelement(liste^.items[pz])^.ist_Markiert then inc(i);
    zaehle_marken := i;
  end;
end;{zaehle_marken}

procedure TGEdit.hintergrundbild_exportieren;
var
  fullfilename: array[0..255] of Char;
  projekt: shortstring;
begin
  speicherndialog.initialdir := pakmaform.lade_dir;
  projekt := strpas(pakmaform.projektfullfilename);
  if projekt = '' then speicherndialog.filename := '*.bmp'
	else
  begin
    if pos('.', projekt) = 0 then projekt := projekt + '.bmp'
    else projekt := copy(projekt, 1,pos('.', projekt) - 1) + '.bmp';
		speicherndialog.filename := projekt;
  end;
  if speicherndialog.Execute then
  begin
    if pos('.', speicherndialog.FileName) = 0 then speicherndialog.FileName := speicherndialog.FileName + '.bmp';
    strpcopy(fullfilename, speicherndialog.filename);
    if datei_speicherbar(strpas(fullfilename), False) = id_ok then entkomprimiere(td + '\bild' + stri(ausgabe_nr) + '.tmp', strpas(fullfilename))
    else hintergrundbild_exportieren;
  end;
end;


procedure TGedit.verbindung_fixiert;
var 
  tempelement: pelement;
  ergebnis: Longint;
  alt_neu: pelement;
begin
  eigenschaftenform.aufruf := cafixiert;
  eigenschaftenform.element := neu;
  eigenschaftenform.ausgabefenster := self;
  if neu.typ < ed_ausgabe then
  begin
    pelement(neu).element_kopieren(tempElement);
    tempElement.Name := pelement(neu).Name;
  end;
  ergebnis := eigenschaftenform.showmodal;
  while ergebnis = mrIgnore do
    begin
      alt_neu := neu;
		if pakmaform.sperre_eingaben = seabsnullpunkt then nullpunkt_setzen;
    if pakmaform.sperre_eingaben in [serelnullpunkt, senachlaeufer, seSkalaReferenz] then screen.cursor := crcross;
		repeat
			application.ProcessMessages;
		until ((werkzeug = ed_zeiger) and (pakmaform.sperre_eingaben = seabsnullpunkt)) or ((pakmaform.sperre_eingaben in [serelnullpunkt, senachlaeufer, seSkalaReferenz]) and (neu <> NIL) and neu.ist_markiert);
    eigenschaftenform.aufruf := casperre_eingaben;
    if pakmaform.sperre_eingaben in [serelnullpunkt, senachlaeufer, seSkalaReferenz] then
    begin
      eigenschaftenform.verbindung_bezug_index := liste.indexof(neu);
      if neu.s_markiert then eigenschaftenform.verbindung_bezug_punkt := startp;
      if neu.typ = ed_vektor_reihe then
      begin
        if neu.e_markiert then eigenschaftenform.verbindung_bezug_punkt := reihe_endp;
        if pvektor_Reihe(neu).es_markiert then eigenschaftenform.verbindung_bezug_punkt := endp;
      end
      else
      begin
        if neu.e_markiert then eigenschaftenform.verbindung_bezug_punkt := endp;
      end;
      Loesche_markierungen;
      neu := alt_neu;
    end;
    ergebnis := eigenschaftenform.showmodal;
  end;
  if ergebnis = mrOk then
  begin
    if neu.typ < ed_ausgabe then dispose(tempElement, done);
    neu_zeichnen;
    updatemenu(False);
  end
  else if neu.typ < ed_ausgabe then
  begin
    tempElement.s_markiert := neu.s_markiert;
    tempElement.e_markiert := neu.e_markiert;
		if neu.typ = ed_vektor_reihe then pvektor_reihe(tempElement).es_markiert := pvektor_reihe(neu).es_markiert;
    dispose(neu, done);
    liste.items[liste.indexof(neu)] := tempElement;
    neu := tempElement;
		neu_zeichnen;
  end;
(* neu^.verbindung_fixiert;
invalidaterect(handle,nil,true);
updatewindow(handle);
updatemenu(false);*)
end;

procedure TGedit.verbindung_relativ;
  (*var inhalt : PEigenschaften;*)
var 
  tempelement: pelement;
  ergebnis: Longint;
  alt_neu: pelement;
begin
  eigenschaftenform.aufruf := carelativ;
  eigenschaftenform.element := neu;
  eigenschaftenform.ausgabefenster := self;
  if neu.typ < ed_ausgabe then
  begin
    pelement(neu).element_kopieren(tempElement);
    tempElement.Name := pelement(neu).Name;
  end;
  ergebnis := eigenschaftenform.showmodal;
  while ergebnis = mrIgnore do
    begin
      alt_neu := neu;
    if pakmaform.sperre_eingaben = seabsnullpunkt then nullpunkt_setzen;
    if pakmaform.sperre_eingaben in [serelnullpunkt, senachlaeufer, seSkalaReferenz] then screen.cursor := crcross;
    repeat
      application.ProcessMessages;
    until ((werkzeug = ed_zeiger) and (pakmaform.sperre_eingaben = seabsnullpunkt)) or ((pakmaform.sperre_eingaben in [serelnullpunkt, senachlaeufer, seSkalaReferenz]) and (neu <> NIL) and neu.ist_markiert);
    eigenschaftenform.aufruf := casperre_eingaben;
    if pakmaform.sperre_eingaben in [serelnullpunkt, senachlaeufer, seSkalaReferenz] then
		begin
      eigenschaftenform.verbindung_bezug_index := liste.indexof(neu);
      if neu.s_markiert then eigenschaftenform.verbindung_bezug_punkt := startp;
      if neu.typ = ed_vektor_reihe then
      begin
        if neu.e_markiert then eigenschaftenform.verbindung_bezug_punkt := reihe_endp;
        if pvektor_Reihe(neu).es_markiert then eigenschaftenform.verbindung_bezug_punkt := endp;
      end
      else
      begin
        if neu.e_markiert then eigenschaftenform.verbindung_bezug_punkt := endp;
      end;
      Loesche_markierungen;
      neu := alt_neu;
    end;
    ergebnis := eigenschaftenform.showmodal;
  end;
  if ergebnis = mrOk then
  begin
    if neu.typ < ed_ausgabe then dispose(tempElement, done);
    neu_zeichnen;
    updatemenu(False);
  end
  else if neu.typ < ed_ausgabe then
  begin
    tempElement.s_markiert := neu.s_markiert;
    tempElement.e_markiert := neu.e_markiert;
    if neu.typ = ed_vektor_reihe then pvektor_reihe(tempElement).es_markiert := pvektor_reihe(neu).es_markiert;
    dispose(neu, done);
    liste.items[liste.indexof(neu)] := tempElement;
    neu := tempElement;
    neu_zeichnen;
  end;
(*	new(inhalt);
	inhalt^.xbez := '*';
	neu^.verbindung_relativ_set(inhalt);
	verb_rel.eingabe:=inhalt;
	if verb_rel.showmodal=mrok then
	begin
		inhalt^.xbez:=verb_rel.cdx.text;
		inhalt^.ybez:=verb_rel.cdy.text;
		inhalt^.xfaktor:=valr(verb_rel.efaktordx.text);
		inhalt^.yfaktor:=valr(verb_rel.efaktordy.text);
		neu^.verbindung_relativ_get(inhalt);
		invalidaterect(handle,nil,true);
		updatewindow(handle);
	end;
dispose(inhalt);
updatemenu(false);*)
end;

procedure TGedit.verbindung_absolut;
var 
  tempelement: pelement;
  ergebnis: Longint;
  alt_neu: pelement;
begin
  eigenschaftenform.aufruf := caabsolut;
  eigenschaftenform.element := neu;
  eigenschaftenform.ausgabefenster := self;
  if neu.typ < ed_ausgabe then
  begin
    pelement(neu).element_kopieren(tempElement);
    tempElement.Name := pelement(neu).Name;
  end;
  ergebnis := eigenschaftenform.showmodal;
  while ergebnis = mrIgnore do
    begin
			alt_neu := neu;
    if pakmaform.sperre_eingaben = seabsnullpunkt then nullpunkt_setzen;
    if pakmaform.sperre_eingaben in [serelnullpunkt, senachlaeufer, seSkalaReferenz] then screen.cursor := crcross;
    repeat
      application.ProcessMessages;
    until ((werkzeug = ed_zeiger) and (pakmaform.sperre_eingaben = seabsnullpunkt)) or ((pakmaform.sperre_eingaben in [serelnullpunkt, senachlaeufer, seSkalaReferenz]) and (neu <> NIL) and neu.ist_markiert);
    eigenschaftenform.aufruf := casperre_eingaben;
    if pakmaform.sperre_eingaben in [serelnullpunkt, senachlaeufer, seSkalaReferenz] then
    begin
      eigenschaftenform.verbindung_bezug_index := liste.indexof(neu);
      if neu.s_markiert then eigenschaftenform.verbindung_bezug_punkt := startp;
      if neu.typ = ed_vektor_reihe then
      begin
        if neu.e_markiert then eigenschaftenform.verbindung_bezug_punkt := reihe_endp;
        if pvektor_Reihe(neu).es_markiert then eigenschaftenform.verbindung_bezug_punkt := endp;
      end
      else
      begin
        if neu.e_markiert then eigenschaftenform.verbindung_bezug_punkt := endp;
      end;
      Loesche_markierungen;
      neu := alt_neu;
    end;
    ergebnis := eigenschaftenform.showmodal;
  end;
  if ergebnis = mrOk then
  begin
    if neu.typ < ed_ausgabe then dispose(tempElement, done);
    neu_zeichnen;
    updatemenu(False);
  end
  else if neu.typ < ed_ausgabe then
  begin
    tempElement.s_markiert := neu.s_markiert;
		tempElement.e_markiert := neu.e_markiert;
    if neu.typ = ed_vektor_reihe then pvektor_reihe(tempElement).es_markiert := pvektor_reihe(neu).es_markiert;
    dispose(neu, done);
    liste.items[liste.indexof(neu)] := tempElement;
    neu := tempElement;
    neu_zeichnen;
  end;
(*var inhalt  : PEigenschaften;
		ppos    : Pposition;
		ergebnis: boolean;

		FUNCTION Bezugsfenster(horizontal:boolean):Integer;
		Var i,N,pz : Integer;
				nbez:pointer;

		BEGIN {Bezugsfenster}
		if horizontal then
		begin
			if bezug_graphx <> -1 then
			begin
				bezugsfenster := bezug_graphx;
				ergebnis:=true;
			end
			else ergebnis:=false;
		end
		else
		begin
			if bezug_graphy <> -1 then
			begin
				bezugsfenster := bezug_graphy;
				ergebnis:=true;
			end
			else ergebnis:=false;
		end;
		if not ergebnis then
		begin
			N := 0;
			for i := 0 to liste^.count-1 do
				if PElement(Liste^.at(i))^.typ = ed_graph then inc(N);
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
					if pelement(liste^.items[pz])^.typ=ed_graph then nbez:=pelement(liste^.items[pz]);
					inc(pz);
				until (pz=liste^.count) or (nbez<>nil);
				Bezugsfenster := Liste^.indexOf(nbez);
			end;
		END;
		END;  {Bezugsfenster}

begin
 new(inhalt);
 inhalt^.xbez := '*';
 neu^.verbindung_absolut_set(inhalt);
 verb_abs_bg.eingabe:=inhalt;
 IF (bezug_graphx=-1) then verb_abs_bg.isbalkenx:=false else if (PElement(Liste^.at(bezug_graphx))^.typ = ed_balken) then verb_abs_bg.isbalkenx:=true else verb_abs_bg.isbalkenx:=false;
 IF (bezug_graphy=-1) then verb_abs_bg.isbalkeny:=false else if (PElement(Liste^.at(bezug_graphy))^.typ = ed_balken) then verb_abs_bg.isbalkeny:=true else verb_abs_bg.isbalkeny:=false;
 if verb_abs_bg.showmodal=mrok then
 begin
	 inhalt^.xbez:=verb_abs_bg.cid_va_x.text;
	 inhalt^.ybez:=verb_abs_bg.cid_va_y.text;
	 inhalt^.xfaktor:=valr(verb_abs_bg.eid_va_xf.text);
	 inhalt^.yfaktor:=valr(verb_abs_bg.eid_va_yf.text);
	 inhalt^.xskal:=verb_abs_bg.cabs_xskal.text;
	 inhalt^.yskal:=verb_abs_bg.cabs_yskal.text;
	 inhalt^.xgraphbez_x:=trim(copy(verb_abs_bg.cabs_xgraphbez.text,1,pos('->',verb_abs_bg.cabs_xgraphbez.text)-2));
	 inhalt^.xgraphbez_y:=trim(copy(verb_abs_bg.cabs_xgraphbez.text,pos('->',verb_abs_bg.cabs_xgraphbez.text)+3,entry));
	 inhalt^.ygraphbez_x:=trim(copy(verb_abs_bg.cabs_ygraphbez.text,1,pos('->',verb_abs_bg.cabs_ygraphbez.text)-2));
	 inhalt^.ygraphbez_y:=trim(copy(verb_abs_bg.cabs_ygraphbez.text,pos('->',verb_abs_bg.cabs_ygraphbez.text)+3,entry));
	 if verb_abs_bg.rabs_xbereich.checked then inhalt^.xskaltyp:=bereich;
	 if verb_abs_bg.rabs_xgraph.checked then inhalt^.xskaltyp:=graph;
	 if verb_abs_bg.rabs_xbalken.checked then inhalt^.xskaltyp:=balken;
	 if verb_abs_bg.rabs_ybereich.checked then inhalt^.yskaltyp:=bereich;
	 if verb_abs_bg.rabs_ygraph.checked then inhalt^.yskaltyp:=graph;
	 if verb_abs_bg.rabs_ybalken.checked then inhalt^.yskaltyp:=balken;
	 if verb_abs_bg.rid_y_wie_x.checked then inhalt^.yskaltyp:=wiex;
	 if verb_abs_bg.rid_x_wie_y.checked then inhalt^.xskaltyp:=wiey;
	 ppos:=nil;
	 neu^.verbindung_absolut_get(inhalt,ppos);
	 if ppos<>nil then
		begin
		 ppos^.st.xbez := inhalt^.xbez;
		 ppos^.st.ybez := inhalt^.ybez;
		 ppos^.st.f_x  := inhalt^.xfaktor;
		 ppos^.st.f_y  := inhalt^.yfaktor;
		 ppos^.st.typ  := absolut;

		 ppos^.st.xskal := inhalt^.xskal;
		 ppos^.st.xskaltyp := inhalt^.xskaltyp;
		 ppos^.st.xgraphbez_x := inhalt^.xgraphbez_x;
		 ppos^.st.xgraphbez_y := inhalt^.xgraphbez_y;

{&CK11: IN [...,Balken], um auch Balken als Bezugsfenster zuzulassen}
		 if ppos^.st.xskaltyp in [Graph,Balken] THEN
		 BEGIN { Graphenauswahl }
		 ppos^.st.xfenster := Bezugsfenster(true);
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
				 FensterZeiger := @ppos^.st.xfenster;
				 END;
		 END;  { Graphenauswahl }

			 { Fenster-Bezug !!!!!!!!!!!}
		 ppos^.st.yskal := inhalt^.yskal;
		 ppos^.st.yskaltyp := inhalt^.yskaltyp;
		 ppos^.st.ygraphbez_x := inhalt^.ygraphbez_x;
		 ppos^.st.ygraphbez_y := inhalt^.ygraphbez_y;
			 { Fenster-Bezug !!!!!!!!!!!}

{&CK11: IN [...,Balken], um auch Balken als Bezugsfenster zuzulassen}
		 if ppos^.st.yskaltyp in [Graph,Balken] THEN
		 BEGIN { Graphenauswahl }
		 ppos^.st.yfenster := Bezugsfenster(false);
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
	 end;
invalidaterect(handle,nil,true);
updatewindow(handle);
dispose(inhalt);
updatemenu(false);*)
end;

procedure TGedit.Verbindung_mitbewegen;
var 
  tempelement: pelement;
  ergebnis: Longint;
  alt_neu: pelement;
begin
  eigenschaftenform.aufruf := cakonstanteform;
  eigenschaftenform.element := neu;
  eigenschaftenform.ausgabefenster := self;
  if neu.typ < ed_ausgabe then
  begin
    pelement(neu).element_kopieren(tempElement);
    tempElement.Name := pelement(neu).Name;
  end;
  ergebnis := eigenschaftenform.showmodal;
  while ergebnis = mrIgnore do
    begin
      alt_neu := neu;
    if pakmaform.sperre_eingaben = seabsnullpunkt then nullpunkt_setzen;
		if pakmaform.sperre_eingaben in [serelnullpunkt, senachlaeufer, seSkalaReferenz] then screen.cursor := crcross;
    repeat
      application.ProcessMessages;
    until ((werkzeug = ed_zeiger) and (pakmaform.sperre_eingaben = seabsnullpunkt)) or ((pakmaform.sperre_eingaben in [serelnullpunkt, senachlaeufer, seSkalaReferenz]) and (neu <> NIL) and neu.ist_markiert);
    eigenschaftenform.aufruf := casperre_eingaben;
    if pakmaform.sperre_eingaben in [serelnullpunkt, senachlaeufer, seSkalaReferenz] then
    begin
      eigenschaftenform.verbindung_bezug_index := liste.indexof(neu);
      if neu.s_markiert then eigenschaftenform.verbindung_bezug_punkt := startp;
      if neu.typ = ed_vektor_reihe then
      begin
        if neu.e_markiert then eigenschaftenform.verbindung_bezug_punkt := reihe_endp;
        if pvektor_Reihe(neu).es_markiert then eigenschaftenform.verbindung_bezug_punkt := endp;
      end
      else
      begin
        if neu.e_markiert then eigenschaftenform.verbindung_bezug_punkt := endp;
      end;
      Loesche_markierungen;
      neu := alt_neu;
    end;
    ergebnis := eigenschaftenform.showmodal;
  end;
  if ergebnis = mrOk then
  begin
    if neu.typ < ed_ausgabe then dispose(tempElement, done);
    neu_zeichnen;
    updatemenu(False);
  end
  else if neu.typ < ed_ausgabe then
  begin
    tempElement.s_markiert := neu.s_markiert;
    tempElement.e_markiert := neu.e_markiert;
    if neu.typ = ed_vektor_reihe then pvektor_reihe(tempElement).es_markiert := pvektor_reihe(neu).es_markiert;
		dispose(neu, done);
    liste.items[liste.indexof(neu)] := tempElement;
    neu := tempElement;
    neu_zeichnen;
  end;
(*neu^.Verbindung_mitbewegen;
invalidaterect(handle,nil,true);
updatewindow(handle);
updatemenu(false);*)
end;

procedure TGedit.verbindung_referenz;
var 
  tempelement: pelement;
  ergebnis: Longint;
  alt_neu: pelement;
begin
  eigenschaftenform.aufruf := canachlaeufer;
  eigenschaftenform.element := neu;
  eigenschaftenform.ausgabefenster := self;
  if neu.typ < ed_ausgabe then
  begin
		pelement(neu).element_kopieren(tempElement);
    tempElement.Name := pelement(neu).Name;
  end;
  ergebnis := eigenschaftenform.showmodal;
  while ergebnis = mrIgnore do
    begin
      alt_neu := neu;
    if pakmaform.sperre_eingaben = seabsnullpunkt then nullpunkt_setzen;
    if pakmaform.sperre_eingaben in [serelnullpunkt, senachlaeufer, seSkalaReferenz] then screen.cursor := crcross;
    repeat
      application.ProcessMessages;
    until ((werkzeug = ed_zeiger) and (pakmaform.sperre_eingaben = seabsnullpunkt)) or ((pakmaform.sperre_eingaben in [serelnullpunkt, senachlaeufer, seSkalaReferenz]) and (neu <> NIL) and neu.ist_markiert);
		eigenschaftenform.aufruf := casperre_eingaben;
    if pakmaform.sperre_eingaben in [serelnullpunkt, senachlaeufer, seSkalaReferenz] then
    begin
      eigenschaftenform.verbindung_bezug_index := liste.indexof(neu);
      if neu.s_markiert then eigenschaftenform.verbindung_bezug_punkt := startp;
      if neu.typ = ed_vektor_reihe then
      begin
        if neu.e_markiert then eigenschaftenform.verbindung_bezug_punkt := reihe_endp;
        if pvektor_Reihe(neu).es_markiert then eigenschaftenform.verbindung_bezug_punkt := endp;
      end
      else
      begin
        if neu.e_markiert then eigenschaftenform.verbindung_bezug_punkt := endp;
      end;
      Loesche_markierungen;
      neu := alt_neu;
    end;
    ergebnis := eigenschaftenform.showmodal;
  end;
  if ergebnis = mrOk then
  begin
    if neu.typ < ed_ausgabe then dispose(tempElement, done);
    neu_zeichnen;
    updatemenu(False);
  end
  else if neu.typ < ed_ausgabe then
  begin
    tempElement.s_markiert := neu.s_markiert;
    tempElement.e_markiert := neu.e_markiert;
    if neu.typ = ed_vektor_reihe then pvektor_reihe(tempElement).es_markiert := pvektor_reihe(neu).es_markiert;
    dispose(neu, done);
		liste.items[liste.indexof(neu)] := tempElement;
    neu := tempElement;
    neu_zeichnen;
	end;
(* neu^.verbindung_referenz(bezug_index,bezug_punkt);
 invalidaterect(handle,nil,true);
 updatewindow(handle);
 updatemenu(false);*)
end;

procedure TGedit.verbindung_bezug;
begin
  bezug_index := liste^.indexof(neu);
  neu^.verbindung_bezug(bezug_punkt);
  redraw(True);
  updatemenu(False);
end;

procedure TGEdit.verbindung_graphxy;
begin
  bezug_graphx := liste^.indexof(neu);
  bezug_graphy := liste^.indexof(neu);
  redraw(True);
end;

procedure TGEdit.verbindung_graphx;
begin
  bezug_graphx := liste^.indexof(neu);
  redraw(True);
end;

procedure TGEdit.verbindung_graphy;
begin
  bezug_graphy := liste^.indexof(neu);
  redraw(True);
end;

procedure TGEdit.Nullpunkt_setzen;
var 
  DC: HDC;
  str_: array[0..21] of Char;
  zeig: PChar;
begin
	screen.cursor := cur_abs_nullpunkt;
	werkzeug := ed_nullpunkt;
end;

procedure TGEdit.relativen_Nullpunkt_setzen;
var 
  DC: HDC;
  str_: array[0..21] of Char;
  zeig: PChar;
begin
  neu^.setze_relativen_nullpunkt(bezug_index, bezug_punkt);
  redraw(True);
  updatemenu(False);
end;

procedure tgedit.stempeln_diag;
begin
  d_stempeln.cid_stempeln_ein.Checked := stempel_ein;
  d_stempeln.nschritt := stempelschritt;
  if d_stempeln.showmodal = mrOk then
  begin
    stempel_ein := d_stempeln.cid_stempeln_ein.Checked;
    stempelschritt := vali(d_stempeln.cid_stempelschritt.Text);
    if stempelschritt < 1 then stempelschritt := 1;
    neu_zeichnen;
    //		invalidaterect(handle,nil,false);
    updatewindow(handle);
  end;
end;

procedure TGedit.Show_Beziehungen;
var 
  DC, scr: HDC;
  stift, altstift: Hpen;
  pz: Integer;
begin
  for pz := 0 to liste^.Count - 1 do
  begin
    pelement(liste^.items[pz])^.markiert := True;
    if (pelement(liste.items[pz]).s_s.st.typ = absolut) and not pelement(liste.items[pz]).s_s.st.null_noch_setzen and (pelement(liste.items[pz]).s_s.st.ref_index = -1) then
      pelement(liste.items[pz]).s_nullpunkt.markiert := True;
    if (pelement(liste.items[pz]).e_s.st.typ = absolut) and not pelement(liste.items[pz]).e_s.st.null_noch_setzen and (pelement(liste.items[pz]).e_s.st.ref_index = -1) then
      pelement(liste.items[pz]).e_nullpunkt.markiert := True;
	end;
  invalidaterect(handle, NIL, True);
  updatewindow(handle);
  if zwischenspeichern then
  {&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
  begin
    scr := getdc(handle);{&SB1: In Animationsspeicher malen}
    dc := animations_dc;
  end
  else dc := getdc(handle);

  stift := createpen(ps_dot, 1,rgb(255,0,0));
  altstift := selectobject(DC, stift);
  for pz := 0 to liste^.Count - 1 do pelement(liste^.items[pz])^.zeichne_verbindung(dc, liste);
  selectobject(DC, altstift);
  deleteobject(stift);
  for pz := 0 to liste^.Count - 1 do
  begin
    pelement(liste^.items[pz])^.zeichne_marken(dc);
    pelement(liste^.items[pz])^.zeichne_nullpunkt(dc, alle);
  end;
  if zwischenspeichern then
  {&SB1: Unterscheidung, ob Zwischenspeicher oder Schnellaufbau}
  begin
    zeichne_zwischenspeicher(canvas, animations_canvas);{&SB1: Animationsspeicher auf Bildschirm kopieren}
    releaseDC(handle, DC);
  end
  else releasedc(handle, dc);
end;

procedure TGEDit.kopieren;
var
  pz: Integer;
	procedure in_ablage(Teil: PELement);
	var
		kopie: PElement;
	begin{in_ablage}
		if teil^.markiert then
		begin
			kopie := ElementKopie(teil);
			kopie.AltIndex := Liste.IndexOf(teil);
			kopie.AltName := teil.Name;
			if (kopie.s_s.st.typ in [absolut, referenz]) and (kopie.s_s.st.ref_index <> -1) then kopie.s_s.AltRefName := PElement(Liste.Items[kopie.s_s.st.ref_index]).Name else kopie.s_s.AltRefName := '';
			if (kopie.s_s.st.typ = absolut) and (kopie.s_s.st.xskaltyp in [balken, graph]) then kopie.s_s.AltXFensterName := PElement(Liste.Items[kopie.s_s.st.xfenster]).Name else kopie.s_s.AltXFensterName := '';
			if (kopie.s_s.st.typ = absolut) and (kopie.s_s.st.yskaltyp in [balken, graph]) then kopie.s_s.AltYFensterName := PElement(Liste.Items[kopie.s_s.st.yfenster]).Name else kopie.s_s.AltYFensterName := '';
			if (kopie.e_s.st.typ in [absolut, referenz]) and (kopie.e_s.st.ref_index <> -1) then kopie.e_s.AltRefName := PElement(Liste.Items[kopie.e_s.st.ref_index]).Name else kopie.e_s.AltRefName := '';
			if (kopie.e_s.st.typ = absolut) and (kopie.e_s.st.xskaltyp in [balken, graph]) then kopie.e_s.AltXFensterName := PElement(Liste.Items[kopie.e_s.st.xfenster]).Name else kopie.e_s.AltXFensterName := '';
			if (kopie.e_s.st.typ = absolut) and (kopie.e_s.st.yskaltyp in [balken, graph]) then kopie.e_s.AltYFensterName := PElement(Liste.Items[kopie.e_s.st.yfenster]).Name else kopie.e_s.AltYFensterName := '';
			if kopie.typ = ed_vektor_Reihe then
			begin
				if (PVektor_Reihe(kopie).es_s.st.typ in [absolut, referenz]) and (PVektor_Reihe(kopie).es_s.st.ref_index <> -1) then PVektor_Reihe(kopie).es_s.AltRefName := PElement(Liste.Items[PVektor_Reihe(kopie).es_s.st.ref_index]).Name else PVektor_Reihe(kopie).es_s.AltRefName := '';
				if (PVektor_Reihe(kopie).es_s.st.typ = absolut) and (PVektor_Reihe(kopie).es_s.st.xskaltyp in [balken, graph]) then PVektor_Reihe(kopie).es_s.AltXFensterName := PElement(Liste.Items[PVektor_Reihe(kopie).es_s.st.xfenster]).Name else PVektor_Reihe(kopie).es_s.AltXFensterName := '';
				if (PVektor_Reihe(kopie).es_s.st.typ = absolut) and (PVektor_Reihe(kopie).es_s.st.yskaltyp in [balken, graph]) then PVektor_Reihe(kopie).es_s.AltYFensterName := PElement(Liste.Items[PVektor_Reihe(kopie).es_s.st.yfenster]).Name else PVektor_Reihe(kopie).es_s.AltYFensterName := '';
			end;
			{WEnn referenziert, dann Verkn¸pfung lˆschen, also fixiert}
(*					 IF teil^.Typ=ed_Schieber THEN BEGIN  {&CK21: Sonderbehandlung fÅr Schieber nîtig!}
//																					 PSchieber(kopie)^.S_Schieber.visible:=false;
																					 pschieber(kopie)^.S_Schieber.Free;
																				 END;*)
(*      if teil.typ = ed_vektor then
			begin
				pvektor(kopie).relativ_zu_fuss := (teil.e_s.st.typ = absolut) and not teil.e_s.st.null_noch_setzen and (teil.e_s.st.ref_index <> -1) and
					(liste.at(teil.e_s.st.ref_index) = teil) and (teil.e_s.st.ref_punkt = startp);
			end;*)
			pakmaform.ablage^.insert(kopie);
    end;
  end;{in_ablage}
begin{kopieren}
	Pakmaform.AusschneidenFenster := nil;
	if Pakmaform.VerschiebenListe <> nil then Dispose(Pakmaform.VerschiebenListe, Done);
	Pakmaform.VerschiebenListe := nil;
	pakmaform.ablage^.FreeAll;
	for pz := 0 to liste^.Count - 1 do in_ablage(pelement(liste^.items[pz]));
	updatemenu(False);
end;{kopieren}

procedure TGEdit.loeschen;
var
	ausschneid, pz: Integer;
	Element: PElement;
begin
	repeat
		neu := NIL;
		pz := liste^.Count;
		if pz <> 0 then repeat
				dec(pz);
				if pelement(liste^.items[pz])^.markiert then neu := pelement(liste^.items[pz]);
			until (pz = 0) or (neu <> NIL);
		ausschneid := liste^.indexof(neu);
		if neu <> NIL then
		begin
			liste^.Free(neu);
			for pz := 0 to liste^.Count - 1 do pelement(liste^.items[pz])^.Pruefe_Aenderung_2(ausschneid);
			if bezug_index = ausschneid then bezug_index := -1;
			if bezug_index > ausschneid then dec(bezug_index);
			if bezug_graphx = ausschneid then bezug_graphx := -1;
			if bezug_graphx > ausschneid then dec(bezug_graphx);
			if bezug_graphy = ausschneid then bezug_graphy := -1;
			if bezug_graphy > ausschneid then dec(bezug_graphy);
		end;
	until neu = NIL;
	for pz := 0 to liste.Count - 1 do if PElement(liste.items[pz]).Typ = ed_Skala then PSkala(liste.items[pz]).BerechneSkala;
	neu_zeichnen;//invalidaterect(handle,nil,true);
	updatewindow(handle);
	if animationselementeuebersichtform.showing then animationselementeuebersichtform.Update;
	updatemenu(False);
end;

procedure TGEdit.ausschneiden;
var
	ausschneid, pz: Integer;
	Element: PElement;
begin{ausschneiden}
	kopieren;
	Pakmaform.AusschneidenFenster := Self;
	Pakmaform.VerschiebenListe := new(PCollectionX, Init);
	for pz := 0 to Liste.Count - 1 do
	begin
		PElement(Liste.At(pz)).Element_Kopieren(Element);
		Element.Name := PElement(Liste.At(pz)).Name;
		Element.Ebene := PElement(Liste.At(pz)).Ebene;
		Element.Markiert := PElement(Liste.At(pz)).Markiert;
		Pakmaform.VerschiebenListe.Insert(Element);
	end;
	repeat
		neu := NIL;
		pz := liste^.Count;
		if pz <> 0 then repeat
				dec(pz);
				if pelement(liste^.items[pz])^.markiert then neu := pelement(liste^.items[pz]);
			until (pz = 0) or (neu <> NIL);
		ausschneid := liste^.indexof(neu);
		if neu <> NIL then
		begin
			liste^.Free(neu);
			for pz := 0 to liste^.Count - 1 do pelement(liste^.items[pz])^.Pruefe_Aenderung_2(ausschneid);
			if bezug_index = ausschneid then bezug_index := -1;
			if bezug_index > ausschneid then dec(bezug_index);
			if bezug_graphx = ausschneid then bezug_graphx := -1;
			if bezug_graphx > ausschneid then dec(bezug_graphx);
			if bezug_graphy = ausschneid then bezug_graphy := -1;
			if bezug_graphy > ausschneid then dec(bezug_graphy);
		end;
	until neu = NIL;
	for pz := 0 to liste.Count - 1 do if PElement(liste.items[pz]).Typ = ed_Skala then PSkala(liste.items[pz]).BerechneSkala;
	neu_zeichnen;//invalidaterect(handle,nil,true);
	updatewindow(handle);
	if animationselementeuebersichtform.showing then animationselementeuebersichtform.Update;
	updatemenu(False);
end;{ausschneiden}

procedure TGEdit.einfuegen;
var
	pz, pz2, RefIndex, ListenOffset: Integer;
	tempelement: pelement;
	ReferenzName: String;

	procedure in_die_liste(Teil: PELement);
	var
		kopie: PElement;
	begin{in_die_liste}
		kopie := ElementKopie(teil);
		kopie^.fparent := self;
		Kopie.Ebene := AktiveEbene;
		if kopie^.typ = ed_Schieber then
		begin
			pschieber(kopie)^.s_schieber := tscrollvar.Create(pakmaform);
      pschieber(kopie)^.s_schieber.Init(self, pschieber(kopie), 4111, pschieber(kopie).sx, pschieber(kopie).sy, pschieber(kopie).sw, pschieber(kopie).sh,
        pschieber(kopie).eigen.horizontal, pschieber(kopie).eigen.schiebertyp);
			pschieber(kopie)^.s_schieber.parent := self;
			pschieber(kopie)^.s_schieber.min := pschieber(kopie)^.s_schieber_min;
			pschieber(kopie)^.s_schieber.max := pschieber(kopie)^.s_schieber_max;
			pschieber(kopie)^.s_schieber.position := pschieber(kopie)^.s_schieber_position;
    end;
    //					 kopie^.setze_fixiert;
    liste^.insert(kopie);
(*    if (kopie.typ = ed_vektor) and (pvektor(kopie).relativ_zu_fuss) then
    begin
      kopie.e_s.st.ref_index := liste.indexof(kopie);
			kopie.e_s.st.ref_punkt := startp;
      kopie.verschiebe_rel_nullpunkt;
		end;*)
	end;{in_die_liste}
begin{einfuegen}
	if Pakmaform.AusschneidenFenster = Self then
  begin
  	Projekt_Laedt_Gerade := True;
  	Dispose(Liste, Done);
    Liste := Pakmaform.VerschiebenListe;
    Pakmaform.VerschiebenListe := nil;
    for pz := 0 to Liste.Count - 1 do
    begin
			TempElement := PElement(Liste.At(pz));
			if TempElement.Markiert then TempElement.Ebene := AktiveEbene;
			if TempElement^.typ = ed_Schieber then
      begin
        pschieber(TempElement)^.s_schieber := tscrollvar.Create(pakmaform);
				pschieber(TempElement)^.s_schieber.Init(self, pschieber(TempElement), 4111, pschieber(TempElement).sx, pschieber(TempElement).sy, pschieber(TempElement).sw, pschieber(TempElement).sh,
					pschieber(TempElement).eigen.horizontal, pschieber(TempElement).eigen.schiebertyp);
				pschieber(TempElement)^.s_schieber.parent := self;
				pschieber(TempElement)^.s_schieber.min := pschieber(TempElement)^.s_schieber_min;
				pschieber(TempElement)^.s_schieber.max := pschieber(TempElement)^.s_schieber_max;
				pschieber(TempElement)^.s_schieber.position := pschieber(TempElement)^.s_schieber_position;
			end;
			TempElement.Setze_Referenz(Liste);
		end;
		Projekt_Laedt_Gerade := False;
	end
	else
	begin
		if Pakmaform.VerschiebenListe <> nil then Dispose(Pakmaform.VerschiebenListe, Done);
		Pakmaform.VerschiebenListe := nil;
		for pz := 0 to liste.Count - 1 do pelement(liste.at(pz)).Markiert_false;
		ListenOffset := Liste.Count;
		for pz := 0 to pakmaform.ablage^.Count - 1 do in_die_liste(pelement(pakmaform.ablage^.items[pz]));
		for pz := ListenOffset to Liste.Count - 1 do
		begin
			if (pelement(Liste.items[pz]).s_s.st.ref_index <> -1) and (pelement(Liste.items[pz]).s_s.st.typ in [absolut, referenz]) then
			begin
				RefIndex := -1;
				for pz2 := ListenOffset to Liste.Count - 1 do if pelement(Liste.items[pz2]).AltIndex = pelement(Liste.items[pz]).s_s.st.ref_index then
					RefIndex := pz2;
				if RefIndex = -1 then for pz2 := 0 to ListenOffset - 1 do if pelement(Liste.items[pz2]).Name = pElement(Liste.items[pz]).s_s.AltRefName then RefIndex := pz2;
				pelement(Liste.items[pz]).s_s.st.ref_index := RefIndex;
				if RefIndex = -1 then pelement(Liste.items[pz]).s_s.st.typ := fixiert;
			end;
			if (pelement(Liste.items[pz]).e_s.st.ref_index <> -1) and (pelement(Liste.items[pz]).e_s.st.typ in [absolut, referenz]) then
			begin
				RefIndex := -1;
				for pz2 := ListenOffset to Liste.Count - 1 do if pelement(Liste.items[pz2]).AltIndex = pelement(Liste.items[pz]).e_s.st.ref_index then
					RefIndex := pz2;
				if RefIndex = -1 then for pz2 := 0 to ListenOffset - 1 do if pelement(Liste.items[pz2]).Name = pElement(Liste.items[pz]).e_s.AltRefName then RefIndex := pz2;
				pelement(Liste.items[pz]).e_s.st.ref_index := RefIndex;
				if RefIndex = -1 then pelement(Liste.items[pz]).e_s.st.typ := fixiert;
			end;
			if pelement(Liste.items[pz]).typ = ed_vektor_reihe then
				if (pvektor_reihe(Liste.items[pz]).es_s.st.ref_index <> -1) and (pvektor_reihe(Liste.items[pz]).es_s.st.typ in [absolut, referenz]) then
				begin
					RefIndex := -1;
					for pz2 := ListenOffset to Liste.Count - 1 do if pelement(Liste.items[pz2]).AltIndex = pelement(Liste.items[pz]).e_s.st.ref_index then
						RefIndex := pz2;
					if RefIndex = -1 then for pz2 := 0 to ListenOffset - 1 do if pelement(Liste.items[pz2]).Name = pVektor_Reihe(Liste.items[pz]).es_s.AltRefName then RefIndex := pz2;
					pvektor_Reihe(Liste.items[pz]).es_s.st.ref_index := RefIndex;
					if RefIndex = -1 then pvektor_Reihe(Liste.items[pz]).es_s.st.typ := fixiert;

					if (pvektor_reihe(Liste.items[pz]).es_s.st.typ = absolut) then
					begin
						if pvektor_reihe(Liste.items[pz]).es_s.st.xskaltyp in [balken, graph] then
						begin
							RefIndex := -1;
							for pz2 := ListenOffset to Liste.Count - 1 do if pelement(Liste.items[pz2]).AltIndex = pvektor_reihe(Liste.items[pz]).es_s.st.xfenster then
								RefIndex := pz2;
							if RefIndex = -1 then for pz2 := 0 to ListenOffset - 1 do if pelement(Liste.items[pz2]).Name = pvektor_reihe(Liste.items[pz]).es_s.AltXFensterName then RefIndex := pz2;
							pvektor_reihe(Liste.items[pz]).es_s.st.xfenster := RefIndex;
							if RefIndex = -1 then	pvektor_reihe(Liste.items[pz]).es_s.st.xskaltyp := bereich;
						end;
						if pvektor_reihe(Liste.items[pz]).es_s.st.yskaltyp in [balken, graph] then
						begin
							RefIndex := -1;
							for pz2 := ListenOffset to Liste.Count - 1 do if pelement(Liste.items[pz2]).AltIndex = pvektor_reihe(Liste.items[pz]).es_s.st.yfenster then
								RefIndex := pz2;
							if RefIndex = -1 then for pz2 := 0 to ListenOffset - 1 do if pelement(Liste.items[pz2]).Name = pvektor_reihe(Liste.items[pz]).es_s.AltYFensterName then RefIndex := pz2;
							pvektor_reihe(Liste.items[pz]).es_s.st.yfenster := RefIndex;
							if RefIndex = -1 then	pvektor_reihe(Liste.items[pz]).es_s.st.yskaltyp := bereich;
						end;
					end;
				end;

			if (pelement(Liste.items[pz]).s_s.st.typ = absolut) then
			begin
				if pelement(Liste.items[pz]).s_s.st.xskaltyp in [balken, graph] then
				begin
					RefIndex := -1;
					for pz2 := ListenOffset to Liste.Count - 1 do if pelement(Liste.items[pz2]).AltIndex = pelement(Liste.items[pz]).s_s.st.xfenster then
						RefIndex := pz2;
					if RefIndex = -1 then for pz2 := 0 to ListenOffset - 1 do if pelement(Liste.items[pz2]).Name = pElement(Liste.items[pz]).s_s.AltXFensterName then RefIndex := pz2;
					pelement(Liste.items[pz]).s_s.st.xfenster := RefIndex;
					if RefIndex = -1 then	pelement(Liste.items[pz]).s_s.st.xskaltyp := bereich;
				end;
				if pelement(Liste.items[pz]).s_s.st.yskaltyp in [balken, graph] then
				begin
					RefIndex := -1;
					for pz2 := ListenOffset to Liste.Count - 1 do if pelement(Liste.items[pz2]).AltIndex = pelement(Liste.items[pz]).s_s.st.yfenster then
						RefIndex := pz2;
					if RefIndex = -1 then for pz2 := 0 to ListenOffset - 1 do if pelement(Liste.items[pz2]).Name = pElement(Liste.items[pz]).s_s.AltYFensterName then RefIndex := pz2;
					pelement(Liste.items[pz]).s_s.st.yfenster := RefIndex;
					if RefIndex = -1 then	pelement(Liste.items[pz]).s_s.st.yskaltyp := bereich;
				end;
			end;
			if (pelement(Liste.items[pz]).e_s.st.typ = absolut) then
			begin
				if pelement(Liste.items[pz]).e_s.st.xskaltyp in [balken, graph] then
				begin
					RefIndex := -1;
					for pz2 := ListenOffset to Liste.Count - 1 do if pelement(Liste.items[pz2]).AltIndex = pelement(Liste.items[pz]).e_s.st.xfenster then
						RefIndex := pz2;
					if RefIndex = -1 then for pz2 := 0 to ListenOffset - 1 do if pelement(Liste.items[pz2]).Name = pElement(Liste.items[pz]).e_s.AltXFensterName then RefIndex := pz2;
					pelement(Liste.items[pz]).e_s.st.xfenster := RefIndex;
					if RefIndex = -1 then	pelement(Liste.items[pz]).e_s.st.xskaltyp := bereich;
				end;
				if pelement(Liste.items[pz]).e_s.st.yskaltyp in [balken, graph] then
				begin
					RefIndex := -1;
					for pz2 := ListenOffset to Liste.Count - 1 do if pelement(Liste.items[pz2]).AltIndex = pelement(Liste.items[pz]).e_s.st.yfenster then
						RefIndex := pz2;
					if RefIndex = -1 then for pz2 := 0 to ListenOffset - 1 do if pelement(Liste.items[pz2]).Name = pElement(Liste.items[pz]).e_s.AltYFensterName then RefIndex := pz2;
					pelement(Liste.items[pz]).e_s.st.yfenster := RefIndex;
					if RefIndex = -1 then	pelement(Liste.items[pz]).e_s.st.yskaltyp := bereich;
				end;
			end;
			if pelement(Liste.items[pz]).typ = ed_graph then
			begin
				pGrafenFenster(Liste.items[pz]).GetVarData;
				pGrafenFenster(Liste.items[pz]).grafen_einrichten;
			end;
		end;

		for pz := ListenOffset to Liste.Count - 1 do
			if pelement(Liste.items[pz]).typ = ed_skala then
			begin
				ReferenzName := '';
				for pz2 := ListenOffset to Liste.Count - 1 do if pelement(Liste.items[pz2]).AltName = pSkala(Liste.items[pz]).ReferenzName then
					ReferenzName := pelement(Liste.items[pz2]).Name;
				if ReferenzName = '' then	for pz2 := 0 to ListenOffset - 1 do if pelement(Liste.items[pz2]).Name = pSkala(Liste.items[pz]).ReferenzName then ReferenzName := pelement(Liste.items[pz2]).Name;
				pSkala(Liste.items[pz]).ReferenzName := ReferenzName;
				pSkala(Liste.items[pz]).BerechneSkala;
			end;

		for pz := 0 to pakmaform.ablage^.Count - 1 do
		begin
			pelement(pakmaform.ablage^.items[pz]).AltIndex := -1;
			pelement(pakmaform.ablage^.items[pz]).AltName := '';
			pelement(pakmaform.ablage^.items[pz]).s_s.AltRefName := '';
			pelement(pakmaform.ablage^.items[pz]).s_s.AltXFensterName := '';
			pelement(pakmaform.ablage^.items[pz]).s_s.AltYFensterName := '';
			pelement(pakmaform.ablage^.items[pz]).e_s.AltRefName := '';
			pelement(pakmaform.ablage^.items[pz]).e_s.AltXFensterName := '';
			pelement(pakmaform.ablage^.items[pz]).e_s.AltYFensterName := '';
			if pelement(pakmaform.ablage^.items[pz]).Typ = ed_Vektor_Reihe then
			begin
				PVektor_Reihe(pakmaform.ablage^.items[pz]).es_s.AltRefName := '';
				PVektor_Reihe(pakmaform.ablage^.items[pz]).es_s.AltXFensterName := '';
				PVektor_Reihe(pakmaform.ablage^.items[pz]).es_s.AltYFensterName := '';
			end;
		end;
	end;
	Pakmaform.AusschneidenFenster := nil;
	neu_zeichnen;//invalidaterect(handle,nil,true);
	updatewindow(handle);
	if animationselementeuebersichtform.showing then animationselementeuebersichtform.Update;
	updatemenu(False);
end;{einfuegen}

procedure Tgedit.FormDeactivate(Sender: TObject);
var
	alt_closeall: Boolean;
begin
	if fenster_reihenfolge_aendern > 0 then angeordnet := True;{&SB44: neu}

	alt_closeall := closeall;
	closeall := True;
	updatemenu(False);
	{&SB110: ge‰ndert};
	closeall := alt_closeall;

	IstAktiv := False;
	pakmaform.alttopausgabe := pakmaform.topausgabe;
	Pakmaform.bAusgabefensterVorher.Enabled := Pakmaform.AltTopAusgabe > 0;
	Pakmaform.bAusgabefensterNachher.Enabled := Pakmaform.AltTopAusgabe < Pakmaform.Ausgaben.Count - 1;
	if animationselementeuebersichtform.showing then animationselementeuebersichtform.Update;
end;

procedure fenster_nach_vorne(fenster: tgedit);{&SB43: neu}
var
	pz: Integer;
begin
	for pz := 0 to pakmaform.ausgaben^.Count - 1 do if tgedit(pakmaform.ausgaben^.items[pz]).rangfolge_nr < fenster.rangfolge_nr then inc(tgedit(pakmaform.ausgaben^.items[pz]).rangfolge_nr);
	fenster.rangfolge_nr := 1;
end;

procedure Tgedit.FormKeyDown(Sender: TObject; var Key: Word;
	Shift: TShiftState);
var
	temp1, temp2: tpoint;
	zaehler: Longint;
begin
	if (pakmaform.sperre_eingaben <> sekeine) and (Key = vk_escape) and not Abs_Nullpunkt_Justieren then Pakmaform.Sperre_Eingaben := seAbbruch;
	if Abs_Nullpunkt_Justieren then
	begin
		case key of
			vk_left:
			begin
				Abs_Nullpunkt := Point(Abs_Nullpunkt.x - 1, Abs_Nullpunkt.y);
				neu^.Nullpunkt_ist_gewaehlt(Abs_Nullpunkt, Abs_Nullpunkt);
				neu_zeichnen;
			end;
			vk_right:
			begin
				Abs_Nullpunkt := Point(Abs_Nullpunkt.x + 1, Abs_Nullpunkt.y);
				neu^.Nullpunkt_ist_gewaehlt(Abs_Nullpunkt, Abs_Nullpunkt);
				neu_zeichnen;
			end;
			vk_up:
			begin
				Abs_Nullpunkt := Point(Abs_Nullpunkt.x, Abs_Nullpunkt.y - 1);
				neu^.Nullpunkt_ist_gewaehlt(Abs_Nullpunkt, Abs_Nullpunkt);
				neu_zeichnen;
			end;
			vk_down:
			begin
				Abs_Nullpunkt := Point(Abs_Nullpunkt.x, Abs_Nullpunkt.y + 1);
				neu^.Nullpunkt_ist_gewaehlt(Abs_Nullpunkt, Abs_Nullpunkt);
				neu_zeichnen;
			end;
			vk_return, vk_escape:
			begin
				Abs_Nullpunkt_Justieren := False;
				Abs_Nullpunkt_Gewaehlt := False;
				Werkzeug := ed_Zeiger;
			end;
		end;
	end;
	if pakmaform.sperre_eingaben <> sekeine then exit;
	if not Abs_Nullpunkt_Justieren and aendern_gr then case key of
			vk_left:
			begin
				for zaehler := 0 to liste.Count - 1 do if pelement(liste.items[zaehler]).markiert then pelement(liste.items[zaehler]).verschiebe_cursor(animations_dc, - 1,0,temp1, temp2, Shift = [ssShift]);
				neu_zeichnen;
			end;
			vk_right:
			begin
				for zaehler := 0 to liste.Count - 1 do if pelement(liste.items[zaehler]).markiert then pelement(liste.items[zaehler]).verschiebe_cursor(animations_dc, 1,0,temp1, temp2, Shift = [ssShift]);
				neu_zeichnen;
			end;
			vk_up:
			begin
				for zaehler := 0 to liste.Count - 1 do if pelement(liste.items[zaehler]).markiert then pelement(liste.items[zaehler]).verschiebe_cursor(animations_dc, 0, - 1,temp1, temp2, Shift = [ssShift]);
				neu_zeichnen;
			end;
			vk_down:
			begin
				for zaehler := 0 to liste.Count - 1 do if pelement(liste.items[zaehler]).markiert then pelement(liste.items[zaehler]).verschiebe_cursor(animations_dc, 0,1,temp1, temp2, Shift = [ssShift]);
				neu_zeichnen;
			end;
		end;
	pakmaform.FormKeyDown(self, key, shift);
	if Aendern_Gr then Key := 0;
end;

procedure Tgedit.aktualisiere_schieber(var msg: tmessage);
var
	pz, pz2: Longint;
begin
	for pz := 0 to liste.Count - 1 do if (pelement(liste.items[pz]).typ = ed_schieber) and (strpas(pschieber(liste.items[pz]).eigen.varname) <> '') then
		begin
			for pz2 := 0 to tgedit(pakmaform.ausgaben.items[msg.wparam]).liste.Count - 1 do if (pelement(tgedit(pakmaform.ausgaben.items[msg.wparam]).liste.items[pz2]).typ = ed_schieber)
				and (pschieber(tgedit(pakmaform.ausgaben.items[msg.wparam]).liste.items[pz2]).s_schieber <> nil) then
          if (pschieber(tgedit(pakmaform.ausgaben.items[msg.wparam]).liste.items[pz2]).eigen.schiebertyp = pschieber(liste.items[pz]).eigen.schiebertyp) and
            (strpas(pschieber(tgedit(pakmaform.ausgaben.items[msg.wparam]).liste.items[pz2]).eigen.varname) = strpas(pschieber(liste.items[pz]).eigen.varname)) then
          begin
            if (pschieber(tgedit(pakmaform.ausgaben.items[msg.wparam]).liste.items[pz2]).eigen.horizontal = pschieber(liste.items[pz]).eigen.horizontal) then
              pschieber(liste.items[pz]).s_schieber.position := maximum(pschieber(liste.items[pz]).s_schieber.min,
                minimum(pschieber(liste.items[pz]).s_schieber.max, pschieber(tgedit(pakmaform.ausgaben.items[msg.wparam]).liste.items[pz2]).s_schieber.Position))
            else pschieber(liste.items[pz]).s_schieber.position := pschieber(liste.items[pz]).s_schieber.max - maximum(pschieber(liste.items[pz]).s_schieber.min,
                minimum(pschieber(liste.items[pz]).s_schieber.max,
                pschieber(tgedit(pakmaform.ausgaben.items[msg.wparam]).liste.items[pz2]).s_schieber.Position));
          end;
    end;
end;

procedure Tgedit.FormKeyPress(Sender: TObject; var Key: Char);
begin
	if pakmaform.sperre_eingaben <> sekeine then exit;
  pakmaform.FormKeyPress(self, key);
end;

procedure Tgedit.pmAusschneidenClick(Sender: TObject);
begin
	Ausschneiden;
end;

procedure Tgedit.pmKopierenClick(Sender: TObject);
begin
	Kopieren;
end;

procedure Tgedit.pmVerschiebenZuEbeneClick(Sender: TObject);
var
	Zaehler: integer;
	Sichtbar: boolean;
begin
  AktiveEbene := (Sender as TMenuItem).Tag;
  Sichtbar := PEbene(Ebenen.Items[AktiveEbene]).Daten.Sichtbar;
	for Zaehler := 0 to Liste.Count - 1 do if PElement(Liste.Items[Zaehler]).Markiert then
  begin
		PElement(Liste.Items[Zaehler]).Ebene := AktiveEbene;
    PElement(Liste.Items[Zaehler]).Markiert := Sichtbar;
  end;
  Neu_Zeichnen;
  AnimationselementeUebersichtform.Update;
  Pakmaform.UpdateMenuItems(Self);
end;

function TGEdit.Zaehle_Markierte_Elemente: integer;
var
	Zaehler, Anzahl: integer;
begin
	Anzahl := 0;
	for Zaehler := 0 to Liste.Count - 1 do if PElement(Liste.Items[Zaehler]).Markiert then Inc(Anzahl);
	Zaehle_Markierte_Elemente := Anzahl;
end;

procedure TGEdit.ResetEbenen;
var Zaehler: Integer;
begin
  Ebenen.FreeAll;
	Ebenen.Insert(new(PEbene, Init('Standard group')));
	AktiveEbene := 0;
	EbenenGruppen.FreeAll;
	EbenenGruppen.Insert(new(PEbenenGruppe, Init('Standard layer')));
  PEbenenGruppe(EbenenGruppen.Items[0]).Daten.Ebenen[0] := True;
	GewaehlteEbenenGruppe := 0;
end;

procedure TGEdit.SetzeTitel;
begin
  {Vu Phan}
	if Trim(Titel) = '' then Caption := 'Layer ' + Stri(EbenenGruppen.Count - GewaehlteEbenenGruppe) + ': '+ PEbenenGruppe(EbenenGruppen.Items[GewaehlteEbenenGruppe]).Daten.Name
	else Caption := Titel + ': Layer ' + Stri(EbenenGruppen.Count - GewaehlteEbenenGruppe) + ': ' + PEbenenGruppe(EbenenGruppen.Items[GewaehlteEbenenGruppe]).Daten.Name;
end;

procedure Tgedit.FormDestroy(Sender: TObject);
begin
	animations_canvas.Free;
	hintergrund_canvas.Free;

	selectObject(Animations_DC, Animations_AltBitmap);
	DeleteObject(Animations_Bitmap);
	deleteDC(Animations_DC);
	selectObject(Hintergrund_DC, Hintergrund_AltBitmap);
	DeleteObject(Hintergrund_Bitmap);
	deleteDC(Hintergrund_DC);

	if bild_status <> id_bild_keines then bild_bitmap.Free;
	bild_status := id_bild_keines;

	dispose(liste, done);
	Liste := NIL;

(* for fez:=1 to liste^.count-1 do loesche_element(liste^.items^[fez]); {&SB50e: neu}
for pz:=0 to liste^.count-1 do liste^.atdelete(0);
dispose(liste,done); {&SB29: neu}*)

	dispose(vers);
	dispose(EbenenGruppen, Done);
	dispose(Ebenen, Done);
end;

procedure Tgedit.pmBereichsgrenzenClick(Sender: TObject);
begin
	Pakmaform.mbereichsgrenzenClick(Self);
end;

procedure TGEdit.SetzeVideoIntervall(Intervall: Extended);
var Zaehler: Integer;
begin
	for zaehler := 0 to liste^.Count - 1 do if Pelement(liste^.items^[zaehler]).Typ = ed_Video then
		if PVideo(liste^.items^[zaehler]).cVideo.FrameCount > 0 then PVideo(liste^.items^[zaehler]).VideoIntervall := Math.Max(0, Intervall / PVideo(liste^.items^[zaehler]).cVideo.Delay);
end;

procedure TGEdit.ZeichneVideos(IncVideoCounter: Boolean);
var Zaehler: Integer;
begin
	for zaehler := 0 to liste^.Count - 1 do if Pelement(liste^.items^[zaehler]).Typ = ed_Video then
		if (PVideo(liste^.items^[zaehler]).cVideo.FrameCount > 0) and PVideo(liste^.items^[zaehler]).Sichtbar and PEbene(Ebenen.Items[PVideo(Liste.Items[Zaehler]).Ebene]).Daten.Sichtbar then
		begin
			if IncVideoCounter then
			begin
				PVideo(liste^.items^[zaehler]).VideoCounter := PVideo(liste^.items^[zaehler]).VideoCounter + PVideo(liste^.items^[zaehler]).VideoIntervall;
				PVideo(liste^.items^[zaehler]).cVideo.Seek(Round(PVideo(liste^.items^[zaehler]).VideoCounter));
			end;
(*			animations_canvas.brush.color := clwhite;
			animations_canvas.pen.color := clwhite;
			animations_canvas.rectangle(PVideo(liste^.items^[zaehler]).startpos.x, PVideo(liste^.items^[zaehler]).startpos.y, PVideo(liste^.items^[zaehler]).startpos.x + PVideo(liste^.items^[zaehler]).cVideo.Width, PVideo(liste^.items^[zaehler]).startpos.y + PVideo(liste^.items^[zaehler]).cVideo.Height);*)
			PVideo(liste^.items^[zaehler]).cVideo.DrawFrameToDC(animations_DC, PVideo(liste^.items^[zaehler]).startpos.x, PVideo(liste^.items^[zaehler]).startpos.y);
			zeichne_zwischenspeicher_transparent(animations_DC, Hintergrund_DC, Rect(PVideo(liste^.items^[zaehler]).startpos.x, PVideo(liste^.items^[zaehler]).startpos.y, PVideo(liste^.items^[zaehler]).startpos.x + PVideo(liste^.items^[zaehler]).cVideo.Width, PVideo(liste^.items^[zaehler]).startpos.y + PVideo(liste^.items^[zaehler]).cVideo.Height));
		end;
end;

procedure Tgedit.FormKeyUp(Sender: TObject; var Key: Word;
	Shift: TShiftState);
begin
	pakmaform.FormKeyUp(self, key, shift);
end;

procedure Tgedit.pmGanznachhintenClick(Sender: TObject);
var
	kopie: PElement;
	ausschneid: Integer;
	save_index_s,
	save_index_e,
	save_index_es: Integer;
	pz, pz2: Integer;
begin{NachHinten}
	kopie := ElementKopie(neu);
	if kopie <> NIL then
	begin
		kopie.Name := neu.Name;
		Kopie.Ebene := Neu.Ebene;
		if kopie^.typ = ed_Schieber then
		begin
			pschieber(kopie)^.s_schieber := tscrollvar.Create(pakmaform);
			pschieber(kopie)^.s_schieber.Init(self, pschieber(kopie), 4111, pschieber(kopie).sx, pschieber(kopie).sy, pschieber(kopie).sw, pschieber(kopie).sh,
				pschieber(kopie).eigen.horizontal, pschieber(kopie).eigen.schiebertyp);
			pschieber(kopie)^.s_schieber.parent := self;
			pschieber(kopie)^.s_schieber.min := pschieber(kopie)^.s_schieber_min;
			pschieber(kopie)^.s_schieber.max := pschieber(kopie)^.s_schieber_max;
			pschieber(kopie)^.s_schieber.position := pschieber(kopie)^.s_schieber_position;
		end;
		ausschneid := Liste^.indexof(neu);
		save_index_s := -1;
		save_index_e := -1;
		save_index_es := -1;
		//  neu^.Element_kopie_3(ausschneid,save_index_s,save_index_e,save_index_es);
		liste^.Free(Neu);
		for pz := 0 to liste^.Count - 1 do
		begin
			pelement(liste^.items[pz]).pruefe_aenderung(ausschneid, -2);
			for pz2 := ausschneid - 1 downto 0 do pelement(liste^.items[pz]).pruefe_aenderung(pz2, pz2 + 1);
			pelement(liste^.items[pz]).pruefe_aenderung(-2, 0);
		end;
		liste^.atInsert(0, kopie);
		//	kopie^.Element_kopie_2(save_index_s,save_index_e,save_index_es);

		kopie.pruefe_aenderung(ausschneid, -2);
		for pz2 := ausschneid - 1 downto 0 do kopie.pruefe_aenderung(pz2, pz2 + 1);
		kopie.pruefe_aenderung(-2, 0);
		neu := kopie;

		neu_zeichnen;
		if animationselementeuebersichtform.showing then animationselementeuebersichtform.Update;
		updatemenu(False);
	end;
end;

procedure Tgedit.pmGanznachvorneClick(Sender: TObject);
var
	kopie: PElement;
	ausschneid,
	save_index_s,
	save_index_e,
	save_index_es: Integer;
	pz, pz2: Integer;
begin{NachVorne}
	kopie := ElementKopie(neu);
	if kopie <> NIL then
	begin
		kopie.Name := neu.Name;
		Kopie.Ebene := Neu.Ebene;
		if kopie^.typ = ed_Schieber then
		begin
			pschieber(kopie)^.s_schieber := tscrollvar.Create(pakmaform);
			pschieber(kopie)^.s_schieber.Init(self, pschieber(kopie), 4111, pschieber(kopie).sx, pschieber(kopie).sy, pschieber(kopie).sw, pschieber(kopie).sh,
				pschieber(kopie).eigen.horizontal, pschieber(kopie).eigen.schiebertyp);
			pschieber(kopie)^.s_schieber.parent := self;
			pschieber(kopie)^.s_schieber.min := pschieber(kopie)^.s_schieber_min;
			pschieber(kopie)^.s_schieber.max := pschieber(kopie)^.s_schieber_max;
			pschieber(kopie)^.s_schieber.position := pschieber(kopie)^.s_schieber_position;
		end;
		save_index_s := -1;
		save_index_e := -1;
		save_index_es := -1;
		ausschneid := liste^.indexof(Neu);
		//    neu^.Element_kopie_1(ausschneid,save_index_s,save_index_e,save_index_es);

		liste^.Free(Neu);
		for pz := 0 to liste^.Count - 1 do
		begin
			pelement(liste^.items[pz]).pruefe_aenderung(ausschneid, -2);
			for pz2 := ausschneid + 1 to liste.Count do pelement(liste^.items[pz]).pruefe_aenderung(pz2, pz2 - 1);
			pelement(liste^.items[pz]).pruefe_aenderung(-2, liste^.Count);
		end;

		//	kopie^.Element_kopie_2(save_index_s,save_index_e,save_index_es);
		liste^.AtInsert(liste^.count, kopie);

		kopie.pruefe_aenderung(ausschneid, -2);
		for pz2 := ausschneid + 1 to liste.Count - 1 do kopie.pruefe_aenderung(pz2, pz2 - 1);
		kopie.pruefe_aenderung(-2, liste^.Count - 1);
		neu := kopie;

		neu_zeichnen;
		if animationselementeuebersichtform.showing then animationselementeuebersichtform.Update;
		updatemenu(False);
	end;
end;

end.
