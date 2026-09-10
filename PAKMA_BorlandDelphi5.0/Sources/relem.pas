(*     Pos1.x:=startpos.x + round(dxx*Element_Anzahl/neu_anz);
		 Pos1.y:=startpos.y + round(dyy*Element_Anzahl/neu_anz);
		 Pos2.x:=endpos.x + round(dxx*Element_Anzahl/neu_anz);
		 Pos2.y:=endpos.y + round(dyy*Element_Anzahl/neu_anz);*)
{Unit welche die Routinen der Reihenelemente umfaﬂt}

{&SB72: Reihenvektoren wieder eingef¸hrt}

{&CK2a-h: Beim Zeichnen von Reihenelementen mu· darauf geachtet werden, da·
			 nur die aktuelle Anzahl von Elementen gezeichnet wird, obwohl die
			 Kollektion mehr Elemente enthalten kann.
			 (Diese mÅssen fÅr das graphische Lîschen auch erhalten bleiben.)
			 Die Anzahl steht in ELEMENT_ANZAHL_NEU; ELEMENT_ANZAHL stimmt nicht
			 immer und wird daher jetzt fÅr Zeichenprozeduren nicht mehr verwendet.
			 Der Fehler war beim nÑchsten Laden zu sehen, wenn die mit verÑnderter
			 Elementanzahl abgespeichert wurde.
{&CK1: Variablenliste jetzt aus VarlistFeld^ }

{&CK0: PAKRELT1.INC, PAKRELT1.INC, PK4.INC, PK5.INC existieren nicht mehr,
			 sondern sind hier direkt eingefÅgt. Das Konzept der Include-Dateien
			 ist lediglich ein Ausweg fÅr Speicherprobleme mit Editoren, hat aber
			 aufs Programmieren sonst keine Auswirkungen - die Verteilung von
			 zusammengehîrendem Code auf verschiedene Dateien ist aber bei der
			 Fehlersuche ziemlich lÑstig.
}
unit Relem;

interface

uses wintypes, winprocs, pakobj, pakconst, pakglob, sysutils, controls,
	msutils, classes, elemente, forms, stdctrls, fpakout, graphics, fdebug, dcavi;

{ $ I pakrelt1.inc} {Deklarationen f¸r TElement_Reihe und Erben}
{jetzt direkt eingebunden:}

{%PK2 Anfang}
type

  TPos_struct_Reihe = record
    typ: TVerb_typ;
    xbez,
    ybez: String[entry];

		Elt_Nr: Integer;
    pos_,
    pos_alt,
    puffer: Tpoint;
    markiert: Boolean;

    index_x, {Index des linearisierten evtl. mehrdimensionalen Feldes}
    index_y: Integer;
    zeiger_auf_x, {Pointer auf ‹bergabewert aus Ausgabebefehl}
    zeiger_auf_y: PReal;

    posr_, {um bei Vektorkette genau zu rechnen}
    posr_alt,
    pufferr,
    nullr: TPointreal;

    r,
    phi: Real48;

    null: Tpoint;
    null_noch_setzen: Boolean;
    zeiger_x,
    zeiger_y: Integer;
    zeiger_ref: ppoint;
    ref_index: Integer;
    ref_punkt: TVerb_punkt;
    ref_dx,
    ref_dy: Integer;
  end;

  TPos_struct_Reihe_save = record
    typ: TVerb_typ;
    xbez,
    ybez: String[entry];

    Elt_Nr: Smallint;
    pos_,
    pos_alt,
    puffer: Tpoints;
    markiert: Boolean;

    index_x, {Index des linearisierten evtl. mehrdimensionalen Feldes}
    index_y: Smallint;
		zeiger_auf_x, {Pointer auf ‹bergabewert aus Ausgabebefehl}
    zeiger_auf_y: PReal;

    posr_, {um bei Vektorkette genau zu rechnen}
    posr_alt,
    pufferr,
    nullr: TPointreal;

    r,
    phi: Real48;

    null: Tpoints;
    null_noch_setzen: Boolean;
    zeiger_x,
    zeiger_y: Smallint;
    zeiger_ref: ppoint;
    ref_index: Smallint;
    ref_punkt: TVerb_punkt;
    ref_dx,
    ref_dy: Smallint;
  end;

  PPosition_Reihe = ^TPosition_Reihe;{‰hnlich wie TPosition}
  TPosition_Reihe = object(tobjectx)
    st_R: TPos_struct_Reihe;
    constructor init(Position: TPoint);
    destructor done; virtual;
    procedure Zeigerinit(Var_num, EinIndex: Integer; komp: Byte);
    procedure bild_k(var punkt: Tpointreal; var fx, fy: Real48; var verb_art: TVerb_typ;
      var polar: Boolean; var phi_sum: Real48; var winkel_summe: Boolean);
    procedure bild_uhr(radi: Integer; var punkt2: Tpoint);
    procedure GetIndex;
    procedure GetZeiger;
    procedure Ausgabeinit; virtual;
    procedure ResetPosition; virtual;
  end;

  PElt_Item = ^TElt_Item;
  TElt_Item = object(tobjectx)
{Die Variablennamen von Telement werden f¸r jedes Reihenexemplar ¸bernommen,
      um Berechnungsroutinen leicht anpassen zu kˆnnen}
    Elt_Nr: Byte;
    s_sR,
		e_sR: PPosition_Reihe;
    s_markiert,
    e_markiert,
    markiert: Boolean;
    typ: TVerb_typ;
    constructor INIT(Nummer: Byte; Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean);
    destructor Done; virtual;
    procedure Zeichnen_Item(DC: HDC); virtual;
    procedure Loeschen_Item(DC: HDC); virtual;
    {PROCEDURE Loeschen_alt_Item(DC:HDC); virtual;}
    procedure zeichne_animation_Item(DC: HDC); virtual;

    procedure berechne_absolut_Item(s_fx, s_fy, e_fx, e_fy: Real48;
      Modus: Byte; var verb_art: TVerb_typ;
      var polar: Boolean;
      var vor_pos: TPointreal; var vektorkette: Boolean;
      var phi_sum: Real48; var winkel_summe: Boolean); virtual;
    procedure berechne_referenziert_Item; virtual;
    procedure berechne_mitlaufen_Item; virtual;

    procedure zeichnen_v_Item(DC: HDC); virtual;
    procedure loeschen_v_Item(DC: HDC); virtual;
    procedure Zeichne_marken_Item(DC: HDC); virtual;
    procedure Loesche_marken_Item(DC: HDC); virtual;
    function Punkt_innerhalb_Item(DC: HDC; Punkt: Tpoint): Boolean; virtual;
    function Liegt_innerhalb_Item(DC: HDC; Bereich: TRect): Boolean; virtual;
    function In_marke_Item(Punkt: TPoint; var marke: PPoint; var op: TOperation;
      var Versatz: PPoint): Boolean; virtual;
    procedure Verschiebe_Item(DC: HDC; dx, dy: Integer); virtual;
    procedure beleg_bereich_Item(var bereich: Trect); virtual;
    {             FUNCTION Eigenschaften_Item(Ap:Pwindowsobject) :boolean; virtual;}
    procedure AusgabeInit_Item; virtual;
    procedure ResetPosition_Item; virtual;
    {             FUNCTION  GetPopupMenu_Item: HMenu; virtual;  }
    procedure Zeigerinit_Item(Var_num, EinIndex: Integer; komp: Byte); virtual;{%PK2: neu um Zeigerinit auf
						 Reihenelemente vererben zu kˆnnen, objektorientierter Stil}
    procedure bez_init_Item({var} xbez, ybez: shortstring); virtual;

  end;


{PElt_Item_Vektor = ^TElt_Item_Vektor;
TElt_Item_Vektor = object(TElt_Item)}
{             CONSTRUCTOR INIT(Position1,Position2 : Tpoint;lfarb,ffarb : TcoloR;markiert_:boolean);
             Destructor Done; virtual;}
{             CONSTRUCTOR Load(Var S: TStream);
             PROCEDURE Store(Var S: TStream);}
{             PROCEDURE Zeichnen_Item(DC :HDC); virtual;
             PROCEDURE Loeschen_Item(DC :HDC); virtual;
             PROCEDURE Loeschen_alt_Item(DC:HDC); virtual;
             PROCEDURE zeichne_animation_Item(DC:HDC); virtual;

             PROCEDURE berechne_absolut_Item(sf_x,sf_y,e_fx,e_fy:real48); virtual;
             PROCEDURE berechne_referenziert_Item; virtual;
             PROCEDURE berechne_mitlaufen_Item; virtual;

             PROCEDURE zeichnen_v_Item(DC :HDC); virtual;
             PROCEDURE loeschen_v_Item(DC : HDC); virtual;
             PROCEDURE Zeichne_marken_Item(DC :HDC); virtual;
             PROCEDURE Loesche_marken_Item(DC :HDC); virtual;
             FUNCTION  Punkt_innerhalb_Item(DC:HDC;Punkt : Tpoint) : Boolean; virtual;
             FUNCTION  Liegt_innerhalb_Item(DC:HDC;Bereich : TRect) : Boolean; virtual;
						 FUNCTION  In_marke_Item(Punkt : TPoint; var marke : PPoint; var op : TOperation;
                                var Versatz : PPoint): boolean; virtual;
						 PROCEDURE Verschiebe_Item(DC: HDC;dx,dy : integer); virtual;
             PROCEDURE beleg_bereich_Item(var bereich : Trect); virtual;}
  {             FUNCTION Eigenschaften_Item(Ap:Pwindowsobject) :boolean; virtual;}
{             PROCEDURE AusgabeInit_Item; virtual;
             PROCEDURE ResetPosition_Item; virtual;
						 FUNCTION  GetPopupMenu_Item: HMenu; virtual;
             PROCEDURE Zeigerinit_Item(Var_num, EinIndex :integer; komp:byte); virtual;}
{%PK2: neu um Zeigerinit auf
             Reihenelemente vererben zu kˆnnen, objektorientierter Stil}

	{ end;}


	PElement_Reihe = ^Telement_Reihe;
	TElement_Reihe = object(TElement)
		Element_anzahl,
		Element_anzahl_merk,
		Element_anzahl_puffer,
		Element_anzahl_alt,
		Element_anzahl_neu,
		Leitelement: Byte;
		Element_Anzahlbez: String[entry];
		Zeiger_auf_anz: pointer;
    reihe_endpos,
    reihe_endpos_alt,
    reihe_puffer_end: Tpoint;
    es_s: Pposition;
    es_markiert: Boolean;
    {polar,      herausgenommen, da jetzt in TElement}
    vektorkette,
    winkel_summe: Boolean;
    Reihe, reihe_alt: pcollectionx;{Collection von TElt_Item}
    endposfit_ausgefuehrt: Boolean;

    constructor INIT(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);
    destructor Done; virtual;
    procedure Zeichnen(DC: HDC); virtual;
    procedure Loeschen(DC: HDC); virtual;
    {PROCEDURE Loeschen_alt(DC:HDC); virtual;}
    procedure zeichne_animation(DC: HDC); virtual;

    procedure Anzahl_bestimmen; virtual;
    procedure Anzahl_bestimmen2; virtual;
    procedure berechne_absolut; virtual;
    procedure berechne_referenziert; virtual;
    procedure berechne_mitlaufen; virtual;

    {PK4:} 
    procedure mitbeweg; virtual;{wird von TGEdit aus Pakout aufgerufen}

    procedure fit_ganze_reihe; virtual;
    procedure fit_endposr; virtual;
    procedure fit_Reihe; virtual;
    procedure fit_Elt_Item; virtual;
    procedure fit_Elt_Item1; virtual;
    procedure einfuegen_fit; virtual;
    procedure ziehen_fit; virtual;
    procedure Set_Puffer; virtual;
    procedure Null_Init; virtual;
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
    procedure beleg_bereich(var bereich: Trect); virtual;
    procedure AusgabeInit; virtual;
    procedure ResetPosition; virtual;
    procedure Zeigerinit; virtual;
    procedure Element_hinzufuegen(Anz_Elte: Byte); virtual;
    procedure Element_loeschen(Anz_Elte: Byte); virtual;
    procedure Element_Anzahl_aendern(Anz_Elte: Integer);

    procedure Element_Kopieren(var P: PElement); virtual;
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
    procedure Pruefe_Aenderung_2(ausschneid_index: Integer); virtual;
    procedure Zeichne_Verbindung(DC: HDC; liste: pCollectionx); virtual;
    procedure get_bezugpos(var bezugpos: TPoint; ref_punkt: TVerb_punkt); virtual;
    procedure setze_referenz(liste: pCollectionx); virtual;
    procedure setze_referenz_2(ref_p: TVerb_punkt; var vpos: PPoint); virtual;
    procedure Skalierung_pos(Fall: Byte; var Skal_pos: PPosition); virtual;

  end;

  PVektor_Reihe = ^TVektor_Reihe;
	TVektor_Reihe = object(TElement_Reihe)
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

    bild_datei: shortstring;
    bitmap_nr: Word;
    Bild_Breite, Bild_Hoehe: Word;
    bild: tbitmap;
    Bild_DC: HDC;
    horizontal_gespiegelt, vertikal_gespiegelt, alt_horizontal, alt_vertikal: Boolean;
    xoffset, yoffset: Smallint;

    constructor INIT(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);
    destructor done; virtual;
    procedure Zeichne_L(DC: HDC); virtual;
    procedure Loesche_L(DC: HDC); virtual;
    procedure Zeichne_res_vek(DC: HDC); virtual;
    procedure Loesche_res_vek(DC: HDC); virtual;
    procedure Zeichne_res_vek_animation(DC: HDC);
    procedure Loesche_res_vek_animation(DC: HDC);
    procedure Zeichnen(DC: HDC); virtual;
    procedure Loeschen(DC: HDC); virtual;
    procedure zeichne_animation(DC: HDC); virtual;

    procedure berechne_absolut; virtual;
    procedure berechne_referenziert; virtual;
    procedure berechne_mitlaufen; virtual;

    function Punkt_innerhalb(DC: HDC; Punkt: Tpoint): Byte; virtual;
    procedure Verschiebe(DC: HDC; dx, dy: Integer; var posi_1, posi_2: TPoint); virtual;
    //						FUNCTION  Eigenschaften(Ap:tform) : boolean; virtual;
    procedure ziehen_fit; virtual;
    procedure Element_hinzufuegen(Anz_Elte: Byte); virtual;
    procedure Element_loeschen(Anz_Elte: Byte); virtual;
		procedure Element_Kopieren(var P: PElement); virtual;
		procedure Zeichne_Verbindung(DC: HDC; liste: pcollectionx); virtual;
		procedure zeichne_nullpunkt(dc: hdc; welche_zeichnen: tnullpunkt_markierte); virtual;
		procedure zeichne_nachlaeufer(dc: hdc); virtual;
		procedure setze_relativen_nullpunkt(bezug_index: Integer; bezug_punkt: TVerb_punkt); virtual;

		procedure maske_erstellen;
		procedure spiegeln(horizontal, vertikal: Boolean);
		procedure Verschiebe_cursor(DC: HDC; dx, dy: Integer; var posi_1, posi_2: TPoint; Shift: Boolean); virtual;
		procedure aktualisiere_elemente;
		procedure verschiebe_abs_versatz; virtual;
  end;

  {Registerungs-Rekord f¸r Stream zur Speicherung der Kollektion:}
{Const
RElt_Item : TStreamRec=( ObjType : 1017;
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
                        load    : @TElement_Reihe.load;
                        store   : @TElement_Reihe.store);       }

  {implementation}


implementation

uses pakmain, paksave, pakgraf;

{ $ I pakrelt2.inc} {Code f¸r TElement_Reihe und Erben}
{jetzt direkt eingebunden}
{%PK2}
{implementation}



{ **************************** }
{ *   TPosition_Reihe        * }
{ **************************** }

constructor TPosition_Reihe.Init(Position: TPoint);
begin
  {TObject.init;}
  with st_r do
  begin
    typ := fixiert;
    pos_ := Position;
    posr_.x := round(Position.x);
    posr_.y := round(Position.y);
    pos_alt := Position;
    posr_alt.x := round(Position.x);
    posr_alt.y := round(Position.y);
    puffer := Position;
    pufferr.x := round(Position.x);
    pufferr.y := round(Position.y);

    index_x := 0;
    index_y := 0;
    new(Zeiger_auf_x);
    new(Zeiger_auf_y);

    null.x := 0;
    null.y := 0;
    {   null:=pos_; }
    null_noch_setzen := True;
    zeiger_x := 0;
    zeiger_y := 0;
    new(zeiger_ref);
    ref_index := 0;
    ref_punkt := startp;
    ref_dx := 0;
    ref_dy := 0;

    zeiger_auf_x := NIL;
    zeiger_auf_y := NIL;
    zeiger_ref := NIL;
  end;
end;

destructor TPosition_Reihe.done;
begin
{	with st_R do
  begin
   Dispose(Zeiger_auf_x);
   Dispose(Zeiger_auf_y);
   Dispose(zeiger_ref);
  end;}
  { TObject.done;}
end;

procedure TPosition_Reihe.Zeigerinit(Var_num, EinIndex: Integer; komp: Byte);
begin{zeigerinit}
  case komp of
    1:
    begin
      st_R.zeiger_x := Var_num;
      st_R.index_x := EinIndex;
      st_R.zeiger_auf_x := Feld^.Zeiger_Auf_Value(Var_num, EinIndex);
    end;
    2:
    begin
      st_R.zeiger_y := Var_num;
      st_R.index_x := EinIndex;
      st_R.zeiger_auf_y := Feld^.Zeiger_Auf_Value(Var_num, EinIndex);
    end;
  end;
end;

procedure TPosition_Reihe.bild_k(var punkt: Tpointreal; var fx, fy: Real48; var verb_art: TVerb_typ;
  var polar: Boolean; var phi_sum: Real48; var winkel_summe: Boolean);
var 
  w: Real48;
  Code: Integer;
  xx, yy, arc: Real48;
begin{bild_k}
  arc := pi / 180;
  if st_R.zeiger_auf_x <> NIL then xx := Real48(st_R.zeiger_auf_x^)
  else if (st_R.xbez = konstant) or
    (st_R.xbez = konstant2) then xx := 1
  else val(st_R.xbez, xx, code);
  if st_R.zeiger_auf_y <> NIL then yy := Real48(st_R.zeiger_auf_y^)
  else if (st_R.ybez = konstant) or
    (st_R.ybez = konstant2) then yy := 1
  else val(st_R.ybez, yy, code);

  if not (polar) then
  begin
    case verb_art{st_R.typ} of
      absolut:
      begin
        st_R.r := sqrt(xx * xx + yy * yy);
        st_R.phi := my_arctan(xx, yy);
        if not (winkel_summe) then
        begin
(*              punkt.x := round(st_R.null.x + fx*xx);
              punkt.y := round(st_R.null.y - fy*yy{real48(st_R.zeiger_auf_y^)});*)
          punkt.x := {st_R.null.x} +fx * xx;
          punkt.y := {st_R.null.y} -fy * yy;
        end 
        else
        begin
          st_R.phi := stutze_Winkel(st_R.phi + phi_sum);
          punkt.x := {st_R.null.x} +fx * st_R.r * cos(st_R.phi * arc);
          punkt.y := {st_R.null.y} -fy * st_R.r * sin(st_R.phi * arc);
        end;
      end;
      relativ:
      begin
        st_R.r := sqrt(xx * xx + yy * yy);
        st_R.phi := my_arctan(xx, yy);
        if not (winkel_summe) then
        begin
          punkt.x := punkt.x + fx * xx;
          punkt.y := punkt.y - fy * yy;
        end
        else
        begin
          st_R.phi := stutze_Winkel(st_R.phi + phi_sum);
          punkt.x := punkt.x + fx * st_R.r * cos(st_R.phi * arc);
          punkt.y := punkt.y - fy * st_R.r * sin(st_R.phi * arc);
        end;
      end;
      referenz:
    end;
  end 
  else
  begin{polar=true}
    if winkel_summe then yy := yy + phi_sum;
    yy := stutze_Winkel(yy);
    case verb_art{st_R.typ} of
      absolut:
      begin
        st_R.r := xx;
        st_R.phi := yy;
        punkt.x := {st_R.null.x + }fx * xx * cos(yy * arc);
        punkt.y := {st_R.null.y - }{fx} -fy * xx * sin(yy * arc);
      end;
      relativ:
      begin
        st_R.r := xx;
        st_R.phi := yy;
        punkt.x := punkt.x + fx * xx * cos(yy * arc);
        punkt.y := punkt.y - {fx}fy * xx * sin(yy * arc);
      end;
      referenz:
    end;
  end;
end;{bild_k}

procedure TPosition_Reihe.bild_uhr(radi: Integer; var punkt2: Tpoint);
var
  anteil: Real48;
begin{bild_uhr}
  {&ms0}
{  anteil := varvalue[st.zeiger_x]/st.f_x;
	punkt2.x := round(sin(anteil*2*pi)*radi);
  punkt2.y := round(-cos(anteil*2*pi)*radi);
}
end;{bild_uhr}

procedure TPosition_Reihe.GetIndex;
begin
end;

procedure TPosition_Reihe.GetZeiger;
begin
end;

procedure TPosition_Reihe.Ausgabeinit;
begin
  st_R.pos_alt := st_R.Pos_;
  {  st_R.posr_alt:=st_R.Posr_;}
  st_R.posr_.x := st_R.pos_.x;
  st_R.posr_.y := st_R.pos_.y;
  st_R.posr_alt := st_R.Posr_;
{  st_R.nullr.x:=st_R.null.x;
  st_R.nullr.y:=st_R.null.y; }
end;

procedure TPosition_Reihe.ResetPosition;
begin
  st_R.pos_ := st_R.pos_alt;
  st_R.posr_ := st_R.posr_alt;
{  st_R.null.x:=round(st_R.nullr.x);
  st_R.null.y:=round(st_R.nullr.y);}
end;

{ *********************** }
{ *   TPos_Reihe        * }
{ *********************** }
{Constructor TPos_Reihe.init(Nummer:integer);
 TObject.init;
 typ := fixiert;
 null.x := 0;
 null.y := 0;
 null_noch_setzen := true;

 Elt_Nr := Nummer;
 new(Zeiger_auf_x);
 new(Zeiger_auf_y);
 new(zeiger_ref);

 index_x := 0;
 index_y := 0;
 zeiger_x := 0;
 zeiger_y := 0;
 ref_index := 0;
 ref_dx := 0;
 ref_dy := 0;
end;

Destructor TPos_Reihe.done; virtual;
 Dispose(Zeiger_auf_x);
 Dispose(Zeiger_auf_y);
 Dispose(zeiger_ref);
end;

Procedure TPos_Reihe.Load(Var S: TStream);
 S.read(index_x,sizeof(index_x));
 S.read(index_y,sizeof(index_y));
end;

Procedure TPos_Reihe.Store(Var S: TStream);
 S.write(index_x,sizeof(index_x));
 S.write(index_y,sizeof(index_y));
end;

Procedure TPos_Reihe.GetIndex;
end;

Procedure TPos_Reihe.GetZeiger;
end;}

{ *********************** }
{ *   TElt_Item         * }
{ *********************** }
constructor TElt_Item.INIT(Nummer: Byte; Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean);
begin
  {TObject.init;}
  Elt_Nr := Nummer;
  s_sR := new(PPosition_Reihe, init(Position1));
  e_sR := new(PPosition_Reihe, init(Position2));
  markiert := markiert_;
end;

destructor TElt_Item.Done;
begin
{s_sR^.done;
e_sR^.done;}
  dispose(s_sR, done);
  dispose(e_sR, done);
  {TObject.done;}
end;

procedure TElt_Item.Zeichnen_Item(DC: HDC);
begin{Zeichen_Item}
{  zeichne_vektor(DC,s_sR^.st_R.pos_,e_sR^.st_R.pos_,l_farbe);
  if markiert then zeichne_marken(DC);
}
end;{Zeichnen_Item}

procedure TElt_Item.Loeschen_Item(DC: HDC);
{var alterstift,
    stift : Hpen;}
begin{Loeschen_Item}
{  zeichne_vektor(DC,s_sR^.st_R.pos_,e_sR^.st_R.pos_,f_weiss);
  if markiert then loesche_marken(DC);
}
end;{Loeschen_Item}

{PROCEDURE TElt_Item.Loeschen_alt_Item(DC:HDC);
begin
end; }
procedure TElt_Item.zeichne_animation_Item(DC: HDC);
begin
end;


{%PK: in den Berechnungsroutinen wird auf einen sauberen objektorientierten
      Progrmmierstil verzichtet, um die Laufzeit mˆglichst kurz zu halten}
procedure TElt_Item.berechne_absolut_Item(s_fx, s_fy, e_fx, e_fy: Real48;
  Modus: Byte; var verb_art: TVerb_typ;
  var polar: Boolean;
  var vor_pos: TPointreal; var vektorkette: Boolean;
  var phi_sum: Real48; var winkel_summe: Boolean);
begin
(*  s_sR^.st_R.pufferr:=s_sR^.st_R.posr_;   {entspricht Startpos}
  e_sR^.st_R.pufferr:=e_sR^.st_R.posr_;   {entspricht Endpos}
  *)
  if vektorkette and (Elt_Nr > 1) then
  begin
    s_sR^.st_R.posr_ := vor_pos;
    {   e_sR^.st_R.nullr:=vor_pos;}
  end;

  if ((Modus and 1) = 1) then
  begin
    {  IF (s_sR^.st_R.typ <> mitbewegen) and (s_sR^.st_R.typ <> referenz) THEN}
    s_sR^.bild_k(s_sR^.st_R.posr_, s_fx, s_fy, verb_art, polar, phi_sum, winkel_summe);
    {     s_sR^.st_R.pos_.x:=round(s_sR^.st_R.posr_.x);}
  end;
  if ((Modus and 2) = 2) then
  begin
    {IF (e_sR^.st_R.typ <> mitbewegen) and (e_sR^.st_R.typ <> referenz) THEN}
    e_sR^.bild_k(e_sR^.st_R.posr_, e_fx, e_fy, verb_art, polar, phi_sum, winkel_summe);
    if vektorkette then
    begin
      e_sR^.st_R.posr_.x := s_sR^.st_R.posr_.x + e_sR^.st_R.posr_.x;
      e_sR^.st_R.posr_.y := s_sR^.st_R.posr_.y + e_sR^.st_R.posr_.y;
    end;
  end;
end;

procedure TElt_Item.berechne_referenziert_Item;
var 
  xx, phi_sum: Real48;
  ty: TVerb_typ;
  polar, winkel_summe: Boolean;
begin{berechne_referenziert}
  writeln('TElt_Item.berechne_referenziert_Item');
  ty := referenz;
  if (s_sR^.st_R.typ = referenz) then s_sR^.bild_k(s_sR^.st_R.posr_, xx, xx, ty,
      polar, phi_sum, winkel_summe);
  if (e_sR^.st_R.typ = referenz) then e_sR^.bild_k(e_sR^.st_R.posr_, xx, xx, ty,
      polar, phi_sum, winkel_summe);
end;{berechne_referenziert}

procedure TElt_Item.berechne_mitlaufen_Item;
var 
  s_pos, e_pos: TPoint;
begin{berechne_mitlaufen}
  writeln('TElt_Item.berechne_mitlaufen_Item');
  s_pos := s_sR^.st_R.Pos_;
  e_pos := e_sR^.st_R.Pos_;
  if s_sR^.st_R.typ = mitbewegen then with s_sR^.st_R do
    begin{start mitbewegt}
      Pos_.x := e_pos.x + ref_dx;
      Pos_.y := e_pos.y + ref_dy;
    end
    {start mitbewegt}
  else if e_sR^.st_R.typ = mitbewegen then with e_sR^.st_R do
    begin{ende mitbewegt}
      Pos_.x := s_pos.x + ref_dx;
      Pos_.y := s_pos.y + ref_dy;
    end;{ende mitbewegt}
end;{berechne_mitlaufen}

procedure TElt_Item.zeichnen_v_Item(DC: HDC);
begin{Zeichen_v_Item}
  {  Zeichnen_Item(DC);}
{  zeichne_vektor(DC,s_sR^.st_R.pos,e_sR^.st_R.pos,l_farbe);
  if markiert then zeichne_marken(DC);}
end;{Zeichnen_v_Item}


procedure TElt_Item.loeschen_v_Item(DC: HDC);
begin
end;

procedure TElt_Item.Zeichne_marken_Item(DC: HDC);
begin{Zeichne_marken}
(*  IF s_sR^.st_R.markiert AND e_sR^.st_R.markiert THEN { Kˆnnte durch Einladen passieren, }
  BEGIN                                               { darf aber auf keinen Fall passieren }
   s_sR^.st_R.markiert := false;                      { f¸hrt zu Systemabsturz }
   e_sR^.st_R.markiert := false;
  END;
  with s_sR^.st_R do z_marke(DC,typ,markiert,pos_.x,pos_.y);
  with e_sR^.st_R do z_marke(DC,typ,markiert,pos_.x,pos_.y);*)
end;{Zeichne_marken}

procedure TElt_Item.Loesche_marken_Item(DC: HDC);
begin{Loesche_marken}
{  with s_sR^.st_R.pos_ do l_marke(DC,x,y);
  with e_sR^.st_R.pos_ do l_marke(DC,x,y);}
end;{Loesche_marken}

function TElt_Item.Punkt_innerhalb_Item(DC: HDC; Punkt: Tpoint): Boolean;
var 
  recht: Trect;
begin
  punkt_innerhalb_Item := False;
  rechteck(s_sR^.st_R.pos_.x, s_sR^.st_R.pos_.y, e_sR^.st_R.pos_.x, e_sR^.st_R.pos_.y, recht);
  if innerhalb_p(@punkt, @recht) then
  begin
    s_sR^.st_R.pos_alt := s_sR^.st_R.pos_;
    e_sR^.st_R.pos_alt := e_sR^.st_R.pos_;
    punkt_innerhalb_Item := True;
    {xxxxxx   if not (Markiert) THEN zeichne_marken_Item(DC);}
    markiert := True;
  end;
end;


function TElt_Item.Liegt_innerhalb_Item(DC: HDC; Bereich: TRect): Boolean;
var 
  Elementbereich: TRect;
  liegt_drinn: Boolean;
begin{Liegt_innerhalb_Item}
  liegt_innerhalb_Item := False;
  Rechteck(s_sR^.st_R.pos_.x, s_sR^.st_R.pos_.y, e_sR^.st_R.pos_.x, e_sR^.st_R.pos_.y, elementbereich);
  Liegt_drinn := innerhalb_r(@Elementbereich, @bereich);
  if liegt_drinn then
  begin
    s_sR^.st_R.pos_alt := s_sR^.st_R.pos_;
    e_sR^.st_R.pos_alt := e_sR^.st_R.pos_;
    markiert := True;
    {zeichne_marken(DC);}
    liegt_innerhalb_Item := True;
  end;
end;{Liegt_innerhalb_Item}


function TElt_Item.In_marke_Item(Punkt: TPoint; var marke: PPoint; var op: TOperation;
  var Versatz: PPoint): Boolean;
begin
end;

procedure TElt_Item.Verschiebe_Item(DC: HDC; dx, dy: Integer);
begin
  s_sR^.st_R.pos_.x := s_sR^.st_R.pos_.x + dx;
  s_sR^.st_R.pos_.y := s_sR^.st_R.pos_.y + dy;
  e_sR^.st_R.pos_.x := e_sR^.st_R.pos_.x + dx;
  e_sR^.st_R.pos_.y := e_sR^.st_R.pos_.y + dy;
end;

procedure TElt_Item.beleg_bereich_Item(var bereich: Trect);
begin
  rechteck(s_sR^.st_R.pos_.x, s_sR^.st_R.pos_.y,
    e_sR^.st_R.pos_.x, e_sR^.st_R.pos_.y, bereich);
end;

{FUNCTION TElt_Item.Eigenschaften_Item(Ap:Pwindowsobject) :boolean; virtual;
end;}
procedure TElt_Item.AusgabeInit_Item;
begin
  s_sR^.Ausgabeinit;
  e_sR^.Ausgabeinit;
end;

procedure TElt_Item.ResetPosition_Item;
begin
  s_sR^.ResetPosition;
  e_sR^.ResetPosition;
end;

{FUNCTION  TElt_Item.GetPopupMenu: HMenu; virtual;
end;}

procedure TElt_Item.Zeigerinit_Item(Var_num, EinIndex: Integer; komp: Byte);
begin
{case komp of
     1: e_sR^.Zeigerinit(Var_num, EinIndex, komp);
     2: e_sR^.Zeigerinit(Var_num, EinIndex, komp);
   end;}
  e_sR^.Zeigerinit(Var_num, EinIndex, komp);
end;

procedure TElt_Item.bez_init_Item({var} xbez, ybez: shortstring);
begin
  e_sR^.st_R.xbez := xbez;
  e_sR^.st_R.ybez := ybez;
end;

{ *********************** }
{ *   TElement_Reihe    * }
{ *********************** }
constructor TElement_Reihe.Init(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);
var 
  i: Integer;
  { Pos1,Pos2:TPoint;}
begin
  TElement.Init(Position1, Position2, lfarb, ffarb, False, nparent);
  Element_anzahl := 1;
  {  str(Element_Anzahl:4,Element_Anzahlbez);}
  {Element_anzahlbez:='4';}
  Leitelement := 0;
  liniendicke := 1;
  {  polar:=false;               }
  vektorkette := False;
  winkel_summe := False;
  Reihe := New(PCollectionx, Init);
  Reihe_alt := New(PCollectionx, Init);

{  for i:=0 to Element_Anzahl-1 do
  begin
     Pos1.x:=Position1.x + i*xAbstand;
     Pos1.y:=Position1.y + i*yAbstand;
     Pos2.x:=Position2.x + i*xAbstand;
     Pos2.y:=Position2.y + i*yAbstand;
     Reihe^.Insert(new(PElt_Item,init(i+1, Pos1,Pos2, lfarb,ffarb, markiert_)));
  end;}
  Reihe^.Insert(new(PElt_Item, init(1, Position1, Position2, lfarb, ffarb, markiert_)));
  {  rs_s^.st.pos:=Pos1;}
  reihe_endpos.x := Position1.x + 3 * xAbstand;
  reihe_endpos.y := Position1.y + 3 * yAbstand;
  Element_Anzahl_aendern(4 - Element_Anzahl);
  str(Element_Anzahl: 4,Element_Anzahlbez);

  es_s := new(PPosition, init);
  es_markiert := False;

  element_anzahl_neu := 4;{&SB72: neu}
end;{TElement_Reihe}

destructor TElement_Reihe.done;
begin
  { dispose(Reihe,done);}
  { dispose(reihe);}
  Reihe^.done;
  reihe_alt^.done;
  {freemem(Vers,sizeof(vers));}
  TElement.done;
end;

procedure TElement_Reihe.Zeichnen(DC: HDC);
begin{Zeichnen}
{Code steht hier nur um ihn evtl. noch auszuprobieren,
 ob schneller als Reihe^.ForEach}
{ for i:= 0 to Element_Anzahl-1 do begin
  startpos:=Reihe^.At(i).s_sR^.st_R.pos_alt;
  endpos:=Reihe^.At(i).e_sR^.st_R.pos_alt;
  loeschen(DC);
  startpos:=Reihe^.At(i).s_sR^.st_R.pos_;
  endpos:=Reihe^.At(i).e_sR^.st_R.pos_;
  zeichnen(DC);
  end;}
end;{Zeichnen}

procedure TElement_Reihe.Loeschen(DC: HDC);
begin{Loeschen}
  { inherited loeschen(DC);}
end;{Loeschen}

procedure TElement_Reihe.zeichne_animation(DC: HDC);
begin{Zeichne_animation}
  {  inherited zeichne_animation(DC);}
end;{Zeichne_animation}

{Folgende Routine paﬂt die Anzahl der Elemente der Reihe w‰hren der Laufzeit an.}
procedure TElement_Reihe.Anzahl_bestimmen;
var 
  hilf: Integer;
  dxx, dyy, wert: Real48;
  i, item, neu_anz, pz: Integer;
  Pos1, Pos2: TPoint;
  {    P0:PElt_Item;}
  procedure fit_reihe1(P: PElt_Item);
  begin
    item := item + 1;
    if neu_anz = 0 then wert := 0 
    else wert := item / neu_anz;
    if {(item>0) and}(item < Element_Anzahl_neu) then
    begin
{           P^.s_sR^.st_R.pos_.x:= round(p0^.s_sR^.st_R.pos_.x + dxx*(item)/neu_anz);
					 P^.s_sR^.st_R.pos_.y:= round(p0^.s_sR^.st_R.pos_.y + dyy*(item)/neu_anz);
					 P^.e_sR^.st_R.pos_.x:= round(p0^.e_sR^.st_R.pos_.x + dxx*(item)/neu_anz);
					 P^.e_sR^.st_R.pos_.y:= round(p0^.e_sR^.st_R.pos_.y + dyy*(item)/neu_anz);}
      P^.s_sR^.st_R.pos_.x := round(startpos.x + dxx * wert);
      P^.s_sR^.st_R.pos_.y := round(startpos.y + dyy * wert);
      P^.e_sR^.st_R.pos_.x := round(endpos.x + dxx * wert);
      P^.e_sR^.st_R.pos_.y := round(endpos.y + dyy * wert);
      P^.s_sR^.st_R.posr_.x := P^.s_sR^.st_R.pos_.x;
      P^.s_sR^.st_R.posr_.y := P^.s_sR^.st_R.pos_.y;
      P^.e_sR^.st_R.posr_.x := P^.e_sR^.st_R.pos_.x;
      P^.e_sR^.st_R.posr_.y := P^.e_sR^.st_R.pos_.y;
    end;
  end;
begin{TElement_Reihe.Anzahl_bestimmen}
  { Element_Anzahl_alt:=Element_Anzahl;}
  if zeiger_auf_anz = NIL then hilf := Element_Anzahl_alt
  else hilf := round(Real48(Zeiger_auf_anz^));
  if hilf < 1 then hilf := 1;
  if hilf > 250 then hilf := 250;
  Element_Anzahl_neu := hilf;
  if Element_Anzahl_neu > Element_Anzahl then
  begin
    Element_Anzahl_aendern(Element_Anzahl_neu - Element_Anzahl);
    zeigerinit;{Zeiger auf neue ReihenElemente m¸ssen initialisiert werden}
  end;

  if not (vektorkette) then
  begin
    {  P0:=Reihe^.at(0);}
    dxx := reihe_endpos.x - startpos.x;
    dyy := reihe_endpos.y - startpos.y;
    neu_anz := Element_Anzahl_neu - 1{+Anz_Elte};
    if neu_anz <= 0 then neu_anz := 1;
    item := -1;
    for pz := 0 to reihe^.Count - 1 do fit_reihe1(pelt_item(reihe^.items[pz]));
  end;
end;

procedure TElement_Reihe.Anzahl_bestimmen2;
begin
  { Element_Anzahl_aendern(Element_Anzahl_neu-Element_Anzahl);}
end;


{%PK: in den Berechnungsroutinen wird auf einen sauberen objektorientierten
      Progrmmierstil verzichtet, um die Laufzeit mˆglichst kurz zu halten}
procedure TElement_Reihe.Berechne_absolut;
var 
  vor_pos: Tpointreal;
  phi_sum: Real48;
  pz: Integer;
  procedure berechne(P: PElt_Item);
  begin
    P^.Berechne_absolut_Item(s_s^.st.f_xb, s_s^.st.f_yb, e_s^.st.f_xb, e_s^.st.f_yb,
      3, e_s^.st.typ, polar, vor_pos, vektorkette, phi_sum, winkel_summe);
    vor_pos := P^.e_sR^.st_R.posr_;
    if True{winkel_summe} then 
    begin
      phi_sum := stutze_Winkel({phi_sum +} p^.e_sR^.st_R.phi);
    end;
    {      P^.Berechne_absolut_Item(s_s^.st.f_x, s_s^.st.f_y, e_s^.st.f_x, e_s^.st.f_y, 3);}
  end;
begin{berechne_absolut}
  inherited Berechne_absolut;
  phi_sum := 0;
  for pz := 0 to reihe^.Count - 1 do berechne(pelt_item(reihe^.items[pz]));
end;{berechne_absolut}

procedure TElement_Reihe.Berechne_referenziert;
var 
  pz: Integer;
  procedure berechne(P: PElt_Item);
  begin
    P^.Berechne_referenziert_Item;
  end;
begin{berechne_referenziert}
  writeln('TElement_Reihe.Berechne_referenziert');
  inherited Berechne_referenziert;
  for pz := 0 to reihe^.Count - 1 do berechne(pelt_item(reihe^.items[pz]));
end;{berechne_referenziert}

procedure TElement_Reihe.Berechne_mitlaufen;
begin{berechne_mitlaufen}
end;{berechne_mitlaufen}

procedure TElement_Reihe.mitbeweg;{wird von TGEdit aus Pakout aufgerufen}
{PK4:auselagert aus Pakout in Element,
           hatte meiner Meinung nach dort sowieso nichts zu suchen!
           War eine Vergewaltigung des Objektorientierten Programmierstils!}
begin{TElement_Reihe.mitbeweg}
  if s_s^.st.typ = mitbewegen then
  begin
    s_s^.st.ref_dx := startpos.x - reihe_endpos.x;
    s_s^.st.ref_dy := startpos.y - reihe_endpos.y;
  end;
  if es_s^.st.typ = mitbewegen then
  begin
    es_s^.st.ref_dx := reihe_endpos.x - startpos.x;
    es_s^.st.ref_dy := reihe_endpos.y - startpos.y;
  end;
end;{TElement_Reihe.mitbeweg}

{Interpoliert alle Elemente zwischen Startpos und reihe_endpos, alle
 Elemente erhalten die L‰nge des ersten Elementes}
procedure TElement_Reihe.fit_ganze_reihe;
var 
  dxx, dyy, wert: Real48;
  dx, dy,
  i, item, neu_anz, pz: Integer;
  procedure fit_reihe1(P: PElt_Item);
  begin
    item := item + 1;
    if item < Element_Anzahl_neu then
    begin
      // vor ƒnderung vom 1.5.2000:
(*					 if neu_anz=0 then wert:=0 else wert:=item/neu_anz;
					 P^.s_sR^.st_R.pos_.x:= round(startpos.x + dxx*wert);
					 P^.s_sR^.st_R.pos_.y:= round(startpos.y + dyy*wert);
					 P^.e_sR^.st_R.pos_.x:= P^.s_sR^.st_R.pos_.x + dx;
					 P^.e_sR^.st_R.pos_.y:= P^.s_sR^.st_R.pos_.y + dy;*)

      if neu_anz = 0 then wert := 0 
      else wert := item / neu_anz;
      P^.s_sR^.st_R.pos_.x := round(startpos.x + dxx * wert);
      P^.s_sR^.st_R.pos_.y := round(startpos.y + dyy * wert);
      P^.e_sR^.st_R.pos_.x := P^.s_sR^.st_R.pos_.x + dx;
      P^.e_sR^.st_R.pos_.y := P^.s_sR^.st_R.pos_.y + dy;
    end;
  end;
begin{TElement_Reihe.fit_Reihe}
  if (es_markiert) and not (vektorkette) then
  begin
    dx := endpos.x - startpos.x;
    dy := endpos.y - startpos.y;
    dxx := reihe_endpos.x - startpos.x;
    dyy := reihe_endpos.y - startpos.y;
    neu_anz := Element_Anzahl_neu - 1;
    item := -1;
    for pz := 0 to reihe^.Count - 1 do fit_reihe1(pelt_item(reihe^.items[pz]));
  end;
end;{TElement_Reihe.fit_Reihe}

{endpos werden die Koordinaten der Spitze des ersten Elementes/Vektors zugeordnet,
 aktualisiert also den Verbindungspunkt endpos}
procedure TElement_Reihe.fit_endposr;
var 
  pp: PElt_Item;
begin
  if Vektorkette then pp := Reihe^.at(minimum(Element_Anzahl_neu, Element_Anzahl) - 1)
  else pp := Reihe^.at(0);
  endpos.x := round(pp^.e_sR^.st_R.posr_.x);
  endpos.y := round(pp^.e_sR^.st_R.posr_.y);
end;

procedure TElement_Reihe.fit_Elt_Item;
var 
  pp: PElt_Item;
begin
  pp := Reihe^.at(0);
  pp^.s_sR^.st_R.pos_ := startpos;
  if Vektorkette then pp := Reihe^.at(minimum(Element_Anzahl_neu, Element_Anzahl) - 1);
  pp^.e_sR^.st_R.pos_ := endpos;
  einfuegen_fit;
end;

procedure TElement_Reihe.fit_Elt_Item1;
var 
  pp: PElt_Item;
begin
  pp := Reihe^.at(0);
  pp^.s_sR^.st_R.pos_ := startpos;
  pp^.s_sR^.st_R.posr_.x := startpos.x;
  pp^.s_sR^.st_R.posr_.y := startpos.y;
end;

procedure TElement_Reihe.fit_Reihe;
var 
  dxx, dyy, wert: Real48;
  i, item, neu_anz, pz: Integer;
  procedure fit_reihe1(P: PElt_Item);
  begin
    item := item + 1;
    if item < Element_Anzahl_neu then
    begin
{           P^.s_sR^.st_R.pos_.x:= round(p0^.s_sR^.st_R.pos_.x + dxx*(item)/neu_anz);
           P^.s_sR^.st_R.pos_.y:= round(p0^.s_sR^.st_R.pos_.y + dyy*(item)/neu_anz);
           P^.e_sR^.st_R.pos_.x:= round(p0^.e_sR^.st_R.pos_.x + dxx*(item)/neu_anz);
           P^.e_sR^.st_R.pos_.y:= round(p0^.e_sR^.st_R.pos_.y + dyy*(item)/neu_anz);}
      if neu_anz = 0 then wert := 0 
      else wert := item / neu_anz;
      P^.s_sR^.st_R.pos_.x := round(startpos.x + dxx * wert);
      P^.s_sR^.st_R.pos_.y := round(startpos.y + dyy * wert);
{           P^.e_sR^.st_R.pos_.x:= round(endpos.x + dxx*(item)/neu_anz);
           P^.e_sR^.st_R.pos_.y:= round(endpos.y + dyy*(item)/neu_anz);}
      P^.s_sR^.st_R.posr_.x := P^.s_sR^.st_R.pos_.x;
      P^.s_sR^.st_R.posr_.y := P^.s_sR^.st_R.pos_.y;
    end;
  end;
begin{TElement_Reihe.fit_Reihe}
  if not (vektorkette) then
  begin
    dxx := reihe_endpos.x - startpos.x;
    dyy := reihe_endpos.y - startpos.y;
    neu_anz := Element_Anzahl_neu - 1;
    item := -1;
    for pz := 0 to reihe^.Count - 1 do fit_reihe1(pelt_item(reihe^.items[pz]));
  end;
end;{TElement_Reihe.fit_Reihe}

procedure TElement_Reihe.einfuegen_fit;
var 
  pp: PElt_Item;
  dx, dy, pz: Integer;
  procedure fit(P: PElt_Item);
  begin
    P^.e_sR^.st_R.pos_.x := P^.s_sR^.st_R.pos_.x + dx;
    P^.e_sR^.st_R.pos_.y := P^.s_sR^.st_R.pos_.y + dy;
  end;
begin
  if not (vektorkette) then
  begin
    dx := endpos.x - startpos.x;
    dy := endpos.y - startpos.y;
  end
  else
  begin
    pp := Reihe^.at(0);
    dx := pp^.e_sR^.st_R.pos_.x - pp^.s_sR^.st_R.pos_.x;
    dy := pp^.e_sR^.st_R.pos_.y - pp^.s_sR^.st_R.pos_.y;
  end;
  for pz := 0 to reihe^.Count - 1 do fit(pelt_item(reihe^.items[pz]));
end;

procedure TElement_Reihe.ziehen_fit;
var 
  sdx, sdy, edx, edy, Elt, pz: Integer;
  pp: PElt_Item;
  procedure fit(P: PElt_Item);
  begin
    Elt := Elt + 1;
    {    if Elt>0 then }
    begin
      P^.s_sR^.st_R.pos_.x := P^.s_sR^.st_R.pos_.x + sdx;
      P^.s_sR^.st_R.pos_.y := P^.s_sR^.st_R.pos_.y + sdy;
      P^.e_sR^.st_R.pos_.x := P^.e_sR^.st_R.pos_.x + edx;
      P^.e_sR^.st_R.pos_.y := P^.e_sR^.st_R.pos_.y + edy;
    end;
  end;
begin
  pp := reihe^.at(0);
  sdx := startpos.x - pp^.s_sR^.st_R.pos_.x;
  sdy := startpos.y - pp^.s_sR^.st_R.pos_.y;
  edx := endpos.x - pp^.e_sR^.st_R.pos_.x;
  edy := endpos.y - pp^.e_sR^.st_R.pos_.y;
  Elt := -1;
  for pz := 0 to reihe^.Count - 1 do fit(pelt_item(reihe^.items[pz]));
{if Element_Anzahl>1 then
   begin
     pp:=reihe^.at(Element_Anzahl-1);
		 reihe_endpos:=pp^.s_sR^.st_R.pos_;
   end
 else}
  begin
    reihe_endpos.x := reihe_endpos.x + sdx;
    reihe_endpos.y := reihe_endpos.y + sdy;
  end;
end;

procedure TElement_Reihe.Set_Puffer;
var 
  pz: Integer;
  procedure setpuf(P: PElt_Item);
  begin
    P^.s_sR^.st_R.pufferr := P^.s_sR^.st_R.posr_;
    P^.e_sR^.st_R.pufferr := P^.e_sR^.st_R.posr_;
    P^.s_sR^.st_R.puffer := P^.s_sR^.st_R.pos_;
    P^.e_sR^.st_R.puffer := P^.e_sR^.st_R.pos_;
  end;
begin
  puffer_start := startpos;
  puffer_end := endpos;
  reihe_puffer_end := reihe_endpos;

  for pz := 0 to reihe^.Count - 1 do setpuf(pelt_item(reihe^.items[pz]));
  Element_Anzahl_puffer := Element_Anzahl_neu;
end;

procedure TElement_Reihe.Null_Init;
{          procedure n_init(P:PElt_Item);far;
          begin
          P^.e_sR^.st_R.null:=P^.s_sR^.st_R.pos_;
          P^.e_sR^.st_R.nullr:=P^.s_sR^.st_R.posr_;
          end;}
begin
  {Reihe^.ForEach(@n_init);}
end;

procedure TElement_Reihe.get_pos;
var 
  Elt, pz: Integer;
  procedure getp(P: PElt_Item);
  begin
    Elt := Elt + 1;
    if (elt <= Element_Anzahl_puffer) or (elt <= Element_Anzahl_neu) then
    begin
      P^.s_sR^.st_R.pos_.x := round(P^.s_sR^.st_R.posr_.x);
      P^.s_sR^.st_R.pos_.y := round(P^.s_sR^.st_R.posr_.y);
      P^.e_sR^.st_R.pos_.x := round(P^.e_sR^.st_R.posr_.x);
      P^.e_sR^.st_R.pos_.y := round(P^.e_sR^.st_R.posr_.y);

      P^.s_sR^.st_R.puffer.x := round(P^.s_sR^.st_R.pufferr.x + 0);
      P^.s_sR^.st_R.puffer.y := round(P^.s_sR^.st_R.pufferr.y + 0);
      P^.e_sR^.st_R.puffer.x := round(P^.e_sR^.st_R.pufferr.x + 0);
			P^.e_sR^.st_R.puffer.y := round(P^.e_sR^.st_R.pufferr.y + 0);
      if vektorkette then if Elt = Element_Anzahl_neu then endpos := P^.e_sR^.st_R.pos_
        else if Elt = 0 then endpos := P^.e_sR^.st_R.pos_;
    end;
  end;
begin
  Elt := 0;
  for pz := 0 to reihe^.Count - 1 do getp(pelt_item(reihe^.items[pz]));
end;

procedure TElement_Reihe.zeichnen_v(DC: HDC);
begin{zeichnen_v}
  {  inherited zeichnen(DC);  }
  zeichnen(DC);
end;{zeichnen_v}

procedure TElement_Reihe.Loeschen_v(DC: HDC);
begin{Loeschen_v}
  { inherited loeschen(DC);}
  Loeschen(DC);
end;{Loeschen_v}

procedure TElement_Reihe.Zeichne_marken(DC: HDC);
var 
  x, y: Integer;
{    procedure zeich_marken(P:PElt_Item);far;
		begin
		Zeichne_marken_Item(DC);
		end;}
begin{TElement_Reihe.Zeichne_marken}
  {inherited Zeichne_marken(DC);}
  {reihe^.ForEach(@zeich_marken);}
  zeichne_elementname(dc);
  x := startpos.x;
  y := startpos.y;
  if s_markiert and e_markiert{and es_markiert} then
  { Kˆnnte durch Einladen passieren, }
  begin{ darf aber auf keinen Fall passieren }
    s_markiert := False;{ f¸hrt zu Systemabsturz }
    e_markiert := False;
    es_markiert := False;
  end;
  z_marke(DC, fparent, s_s^.st.typ, s_markiert, x, y, 'P1', s_markiert);
  x := endpos.x;
  y := endpos.y;
  z_marke(DC, fparent, e_s^.st.typ, e_markiert, x, y, 'P3', e_markiert);
  if not (vektorkette) then 
  begin
    x := reihe_endpos.x;
    y := reihe_endpos.y;
    z_marke(DC, fparent, es_s^.st.typ, es_markiert, x, y, 'P2', es_markiert);
  end;
  if not (tgedit(fparent).werkzeug in [ed_ziehen..ed_ziehen_alu, ed_verschieben]) then if (tgedit(fparent).bezug_index <> -1) and
      (pelement(tgedit(fparent).liste.items[tgedit(fparent).bezug_index]) = @self) then
		begin
      if pakmaform.global_zwischenspeichern then
      begin
        case tgedit(fparent).bezug_punkt of
          startp: tgedit(fparent).animations_canvas.draw(startpos.x - 10,startpos.y - 2,masterpunkt_bmp);
          endp: tgedit(fparent).animations_canvas.draw(endpos.x - 10,endpos.y - 2,masterpunkt_bmp);
          reihe_endp: tgedit(fparent).animations_canvas.draw(reihe_endpos.x - 10,reihe_endpos.y - 2,masterpunkt_bmp);
        end;
      end
      else
      begin
        case tgedit(fparent).bezug_punkt of
          startp: zeichne_bitmap_transparent(dc, startpos.x - 10,startpos.y - 2,masterpunkt_bmp, clwhite);
          endp: zeichne_bitmap_transparent(dc, endpos.x - 10,endpos.y - 2,masterpunkt_bmp, clwhite);
          reihe_endp: zeichne_bitmap_transparent(dc, reihe_endpos.x - 10,reihe_endpos.y - 2,masterpunkt_bmp, clwhite);
        end;
      end;
    end;
  zeichne_nullpunkt(dc, markierte);
  zeichne_nachlaeufer(dc);
end;{TElement_Reihe.Zeichne_marken}


procedure TElement_Reihe.Markiert_false;
begin
  inherited Markiert_false;
  es_markiert := False;
end;

function TElement_Reihe.ist_Markiert: Boolean;
begin
  if s_markiert or e_markiert or (es_markiert and not (vektorkette)) then ist_Markiert := True
  else ist_Markiert := False;
end;

procedure TElement_Reihe.Loesche_marken(DC: HDC);
var 
  x, y: Integer;
{    procedure loesch_marken(P:PElt_Item);far;
    begin
   Loesche_marken_Item(DC);
    end;}
begin
  inherited Loesche_marken(DC);
  {reihe^.ForEach(@loesch_marken);}
  if not (vektorkette) then 
  begin
    x := reihe_endpos.x;
    y := reihe_endpos.y;
    l_marke(DC, x, y);
  end;
end;{Loesche_marken}

function TElement_Reihe.Punkt_innerhalb(DC: HDC; Punkt: Tpoint): Byte;
var
  p_in: Byte;
  pz: Integer;
  procedure punkt_in(P: PElt_Item);
  begin
    if P^.Punkt_innerhalb_Item(DC, Punkt) then 
    begin 
      p_in := Reihe^.indexOf(P);
      {writeln('p_in=',p_in);}
    end;
  end;
begin
  p_in := 255;
  for pz := 0 to reihe^.Count - 1 do punkt_in(pelt_item(reihe^.items[pz]));
  if p_in = 255 then Punkt_innerhalb := 255
  else Punkt_innerhalb := p_in;
end;


{Bei dieser Funktion stellt sich die Frage ob das Reihenobjekt innerhalb
 liegen soll, wenn der erste Vektor innerhalb liegt, oder wenn
 alle innerhalb liegen, vorerst: "eines muﬂ innerhalb liegen"}
function TElement_Reihe.Liegt_innerhalb(DC: HDC; Bereich: TRect): Boolean;
var 
  liegt_drinn: Boolean;
  pz: Integer;
  elementbereich: trect;
	procedure liegt_in(P: PElt_Item);
  begin
    if P^.Liegt_innerhalb_Item(DC, Bereich) then liegt_drinn := True;
  end;
begin{Liegt_innerhalb}
  liegt_drinn := False;
  for pz := 0 to reihe^.Count - 1 do liegt_in(pelt_item(reihe^.items[pz]));
  if liegt_drinn then
  begin
    startp_alt := startpos;
    endp_alt := endpos;
    Reihe_endpos_alt := reihe_endpos;
    markiert := True;
    zeichne_marken(DC);
    liegt_innerhalb := True;
    if (s_s.st.typ = absolut) and not s_s.st.null_noch_setzen and (s_s.st.ref_index = -1) then
    begin
      Rechteck(s_s.st.null.x, s_s.st.null.y, s_s.st.null.x, s_s.st.null.y, elementbereich);
      s_nullpunkt.markiert := innerhalb_r(@Elementbereich, @bereich);
    end;
    if (es_s.st.typ = absolut) and not es_s.st.null_noch_setzen and (es_s.st.ref_index = -1) then
    begin
      Rechteck(es_s.st.null.x, es_s.st.null.y, es_s.st.null.x, es_s.st.null.y, elementbereich);
      e_nullpunkt.markiert := innerhalb_r(@Elementbereich, @bereich);
    end;
  end;
  Liegt_innerhalb := liegt_drinn;
end;{Liegt_innerhalb}

{PK2: Diese Funktion muﬂ noch angepaﬂt werden, wenn ich weiﬂ wie sie
 funktionieren soll. D¸rfen einzelne Reihenobjekte Verbindungen erhalten? }
function TElement_Reihe.In_marke(Punkt: TPoint; var marke: PPoint; var op: TOperation; var Versatz: PPoint): Boolean;
var 
  quadrat: Trect;
  pp: PElt_Item;
begin{in_marke}
  in_marke := False;
  if markiert then
  begin{Pr¸fung}
    {     markenrechteck(startpos.x,startpos.y,quadrat);} { Rechteck um den Startpunkt erzeugen }
    pp := Reihe^.at(0);
    markenrechteck(pp^.s_sR^.st_R.pos_.x, pp^.s_sR^.st_R.pos_.y, quadrat);{ Rechteck um den Startpunkt erzeugen }
    if innerhalb_p(@Punkt, @quadrat) then
    begin{startpunkt}
      startp_alt := startpos;
{       pp^.s_sR^.st_R.pos_alt := pp^.s_sR^.st_R.pos_;
       marke := @pp^.s_sR^.st_R.pos_;}
      marke := @startpos;
      In_marke := True;
      op := all;
      s_markiert := True;
      e_markiert := False;
      es_markiert := False;
      e_nullpunkt.markiert := False;
			if (s_s^.st.typ = absolut) and not s_s^.st.null_noch_setzen and (s_s.st.ref_index = -1) then s_nullpunkt.markiert := True;
    end
    {startpunkt}
    else
    {Pr¸fe Endpunkt}
    begin
      if Vektorkette then pp := Reihe^.at(Element_Anzahl - 1);
      {markenrechteck(endpos.x,endpos.y,quadrat);} { Rechteck um den Endpunkt erzeugen }
      markenrechteck(pp^.e_sR^.st_R.pos_.x, pp^.e_sR^.st_R.pos_.y, quadrat);{ Rechteck um den Startpunkt erzeugen }
      if innerhalb_p(@Punkt, @quadrat) then
      begin{endpunkt}
        endp_alt := endpos;
{           pp^.e_sR^.st_R.pos_alt := pp^.e_sR^.st_R.pos_;
           marke := @pp^.e_sR^.st_R.pos_;}
        marke := @endpos;{hier folgen ƒnderungen, welche durchgef¸hrt werden m¸ssen
           Die Editierfunktion betreffend
           evtl weitere}
        In_marke := True;
        op := all;
        s_markiert := False;
        e_markiert := True;
        es_markiert := False;
        s_nullpunkt.markiert := False;
        e_nullpunkt.markiert := False;
      end
      {endpunkt}
      else {Pr¸fe Reihe_Endpunkt}
			if not (Vektorkette) then
      begin
        markenrechteck(reihe_endpos.x, reihe_endpos.y, quadrat);{ Rechteck um den Reihe_Endpunkt erzeugen }
        if innerhalb_p(@Punkt, @quadrat) then
        begin{endpunkt}
          reihe_endpos_alt := reihe_endpos;
          marke := @reihe_endpos;
          In_marke := True;
          op := all;
          s_markiert := False;
          e_markiert := False;
          es_markiert := True;
          s_nullpunkt.markiert := False;
          if (es_s^.st.typ = absolut) and not es_s^.st.null_noch_setzen and (es_s.st.ref_index = -1) then e_nullpunkt.markiert := True;
        end;
      end
      {Pr¸fe reihe_Endpunkt}
      else
      begin
        s_nullpunkt.markiert := False;
        e_nullpunkt.markiert := False;
      end;
    end;
  end
  {Pr¸fung}
  else
  begin
		s_nullpunkt.markiert := False;
    e_nullpunkt.markiert := False;
  end;
end;{in_marke}


procedure TElement_Reihe.Verschiebe(DC: HDC; dx, dy: Integer; var posi_1, posi_2: TPoint);
var 
  elo: Byte;
  dxx, dyy, Elt, pz: Integer;
  pp: PElt_Item;
  procedure Versch_Item(P: PElt_Item);
  begin
    Elt := Elt + 1;
    P^.Verschiebe_Item(DC, dx, dy);
    {if (Elt=Element_Anzahl-1) then reihe_endpos:=P^.s_sR^.st_R.pos_;}
  end;
  procedure dehne(P: PElt_Item);
  var 
    dx, dy: Integer;
  begin
    Elt := Elt + 1;
    {inde:=reihe^.indexOf(P)};
    dx := startpos.x + round(dxx / elo * Elt) - P^.s_sR^.st_R.pos_.x;
    dy := startpos.y + round(dyy / elo * Elt) - P^.s_sR^.st_R.pos_.y;
    P^.Verschiebe_Item(DC, dx, dy);
    if Elt = Element_Anzahl - 1 then reihe_endpos := P^.s_sR^.st_R.pos_;
	end;
begin{Verschieben}
  if markiert then
  begin
    if s_nullpunkt.markiert then
    begin
      s_s^.st.null.x := s_s^.st.null.x + dx;
      s_s^.st.null.y := s_s^.st.null.y + dy;
    end;
    if e_nullpunkt.markiert then
    begin
      es_s^.st.null.x := es_s^.st.null.x + dx;
      es_s^.st.null.y := es_s^.st.null.y + dy;
    end;
    elo := punkt_innerhalb(DC, Posi_1);
    if (elo < 1) or (elo = 255) then
    begin
      loeschen_v(DC);
      startpos.x := startpos.x + dx;
      startpos.y := startpos.y + dy;
      endpos.x := endpos.x + dx;
      endpos.y := endpos.y + dy;
      reihe_endpos.x := reihe_endpos.x + dx;
      reihe_endpos.y := reihe_endpos.y + dy;
      Elt := -1;
      for pz := 0 to reihe^.Count - 1 do versch_item(pelt_item(reihe^.items[pz]));
      zeichnen_v(DC);
		end
    else if (elo < 255) then 
    begin
      loeschen_v(DC);
      pp := Reihe^.at(elo);
      dxx := pp^.s_sR^.st_R.pos_.x - startpos.x + dx;
      dyy := pp^.s_sR^.st_R.pos_.y - startpos.y + dy;
      Elt := -1;
      for pz := 0 to reihe^.Count - 1 do dehne(pelt_item(reihe^.items[pz]));
      zeichnen_v(DC);
    end;
  end;
end;{Verschieben}

procedure TElement_Reihe.beleg_bereich(var bereich: Trect);
var 
  pz: Integer;
  procedure Beleg_Ber(P: PElt_Item);
  var 
    Item_Bereich: TRect;
  begin
    P^.beleg_bereich_Item(Item_Bereich);
    grossbereich(bereich, Item_Bereich, bereich);
  end;
var 
  PP: PElt_Item;
begin{beleg_bereich}
	{ rechteck(startpos.x,startpos.y,endpos.x,endpos.y,bereich);}
{ rechteck(reihe^.at(0)^.s_sR^.st_R.pos_.x, reihe^.at(0)^.s_sR^.st_R.pos_.y,
          reihe^.at(0)^.e_sR^.st_R.pos_.x, reihe^.at(0)^.e_sR^.st_R.pos_.y,
          bereich);} {erstes Rechteck initialisieren}
  pp := reihe^.at(0);
  pp^.beleg_Bereich_Item(bereich);{erstes Rechteck initialisieren}
  for pz := 0 to reihe^.Count - 1 do beleg_ber(pelt_item(reihe^.items[pz]));
end;{beleg_bereich}

procedure TElement_Reihe.AusgabeInit;
var 
  pz: Integer;
  tempelement: pelt_item;
  procedure AusInit(P: PElt_Item);
  begin
    P^.Ausgabeinit_Item;
  end;
begin{AusgabeInit}
  sichtbar := True;
  l_farbe_alt := l_farbe;
  f_farbe_alt := f_farbe;
  startp_alt := startpos;
  endp_alt := endpos;
  reihe_endpos_alt := reihe_endpos;
  for pz := 0 to reihe^.Count - 1 do (* begin
	 tempelement:=new(pelt_item,init(pelt_item(reihe^.items[pz])^.Elt_Nr,pelt_item(reihe^.items[pz])^.s_sr^.st_r.pos_,pelt_item(reihe^.items[pz])^.e_sr^.st_r.pos_,0,0,pelt_item(reihe^.items[pz])^.markiert));
	 tempelement.ausgabeinit_item;
//	 tempelement^:=pelt_item(reihe^.items[pz])^;
//	 tempelement.s_sR^:=pelt_item(reihe^.items[pz]).s_sr^;
//	 tempelement.e_sR^:=pelt_item(reihe^.items[pz]).e_sr^;
	 reihe_alt^.insert(tempelement);
 end;*)
    ausinit(pelt_item(reihe^.items[pz]));
  Element_Anzahl_alt := Element_Anzahl;
  Element_Anzahl_puffer := Element_Anzahl;
  { Element_Anzahl_aendern(250-Element_Anzahl);}{xxxxxx}
  Element_Anzahl_neu := Element_Anzahl_alt;
  {Null_Init;}
end;{AusgabeInit}

procedure TElement_Reihe.ResetPosition;
var 
  pz: Integer;
  tempelement: pelt_item;
  procedure ResetPos(P: PElt_Item);
  begin
    {      inherited ResetPosition;}
    P^.ResetPosition_Item;
  end;
begin{ResetPosition}
  sichtbar := True;
  l_farbe := l_farbe_alt;
  f_farbe := f_farbe_alt;
  Element_Anzahl_aendern(Element_Anzahl_alt - Element_Anzahl);
	Element_Anzahl_neu := Element_Anzahl;
  startpos := startp_alt;
  endpos := endp_alt;
  reihe_endpos := reihe_endpos_alt;

  //	reihe^.freeall;
  for pz := 0 to reihe^.Count - 1 do (* begin
	 tempelement:=new(pelt_item,init(pelt_item(reihe_alt^.items[pz])^.Elt_Nr,pelt_item(reihe_alt^.items[pz])^.s_sr^.st_r.pos_,pelt_item(reihe_alt^.items[pz])^.e_sr^.st_r.pos_,0,0,pelt_item(reihe_alt^.items[pz])^.markiert));
	 tempelement.resetposition_item;
//	 tempelement^:=pelt_item(reihe_alt^.items[pz])^;
//	 tempelement.s_sR^:=pelt_item(reihe_alt^.items[pz]).s_sr^;
//	 tempelement.e_sR^:=pelt_item(reihe_alt^.items[pz]).e_sr^;
	 reihe^.insert(tempelement);
 end;
	reihe_alt^.freeall;
	Element_Anzahl_neu:=reihe^.count;*)
    resetpos(pelt_item(reihe^.items[pz]));
end;{ResetPosition}

procedure TElement_Reihe.Zeigerinit;
{%PK2: neu um Zeigerinit auf Reihenelemente
						 vererben zu kˆnnen, objektorientierter Stil}
var 
  komp, IndNr: Byte;
  i, Var_num, pz: Integer;
  gef: Boolean;
  dims, d2: TIndexArray;
{  procedure gross(var wort:string);
    var i: integer;
    begin
			for i:=1 to length(wort) do wort[i]:=UPCase(wort[i]);
    end;}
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
  procedure zeiginit(P: PElt_Item);
  var 
    Einindex: Integer;
  begin
    EinIndex := Feld^.MehrIndex_to_EinIndex(Var_num, dims);
    P^.Zeigerinit_Item(Var_num, EinIndex, komp);{Aufruf von TElt_Item.zeigerinit}
    if (IndNr > 0) then dims[IndNr] := dims[IndNr] + 1;
  end;
  procedure zeiginit_nil(P: PElt_Item);
  var 
    Einindex: Integer;
  begin
    P^.Zeigerinit_Item(0, 0, komp);{Aufruf von TElt_Item.zeigerinit}
  end;
  procedure bez_init(P: PElt_Item);
	begin
    P^.bez_init_Item(e_s^.st.xbez, e_s^.st.ybez);
  end;
begin{TElement_Reihe.Zeigerinit}
(* if (s_s^.st.typ = absolut) or (s_s^.st.typ = relativ) then
    begin  {Initialisierung der Zeiger bei Verkn¸pfung absolut}
    s_s^.st.zeiger_auf_x:=Feld^.Zeiger_auf_ArrayValue_by_Name(s_s^.st.xbez);
    s_s^.st.zeiger_auf_y:=Feld^.Zeiger_auf_ArrayValue_by_Name(s_s^.st.ybez);
    end
  else
    begin
    s_s^.st.zeiger_auf_x:=nil;
    s_s^.st.zeiger_auf_y:=nil;
    end;

 if ((es_s^.st.typ = absolut) or (es_s^.st.typ = relativ)) and not(vektorkette) then
    begin  {Initialisierung der Zeiger bei Verkn¸pfung absolut}
    es_s^.st.zeiger_auf_x:=Feld^.Zeiger_auf_ArrayValue_by_Name(es_s^.st.xbez);
    es_s^.st.zeiger_auf_y:=Feld^.Zeiger_auf_ArrayValue_by_Name(es_s^.st.ybez);
    end
  else
    begin
    es_s^.st.zeiger_auf_x:=nil;
    es_s^.st.zeiger_auf_y:=nil;
    end;*)
  s_s^.zeigerinit;
  es_s^.zeigerinit;

  for pz := 0 to reihe^.Count - 1 do bez_init(pelt_item(reihe^.items[pz]));

  if (e_s^.st.typ = absolut) or (e_s^.st.typ = relativ) then
  begin{ if }
    {zun‰chst Zeiger f¸r x-Koordinate festlegen:}
    Var_num := 0;
    gef := False;
    komp := 1;
    repeat
      inc(Var_num);
      if (gross(trim(NurVarName(Feld^.VarName[Var_num]))) = gross(NurVarName(e_s^.st.xbez))) and (gross(NurVarName(e_s^.st.xbez)) <> '') then
      begin
        e_s^.st.zeiger_x := Var_num;
        gef := True;
        {%PK4}
        IndNr := GetIndexNr(e_s^.st.xbez);
        Feld^.Indexstring_to_Array(e_s^.st.xbez, dims);
        Feld^.Get_Indexlist_by_Varnum(Var_num, d2);
        if (IndNr > 0) then dims[IndNr] := d2[IndNr];
        e_s^.st.zeiger_auf_x := Feld^.Zeiger_Auf_ArrayValue(Var_num, dims);
        for pz := 0 to reihe^.Count - 1 do zeiginit(pelt_item(reihe^.items[pz]));
        {}
      end;
    until gef or (Var_num >= Variable_MaxAnzahl);
    if not (gef) then 
    begin 
			e_s^.st.zeiger_x := 0;
      e_s^.st.zeiger_auf_x := NIL;
      for pz := 0 to reihe^.Count - 1 do zeiginit(pelt_item(reihe^.items[pz]));
    end;
  end;

  {jetzt entsprechend f¸r y-Koordinate:}
  Var_num := 0;
  gef := False;
  komp := 2;
  repeat
    inc(Var_num);
    if (gross(trim(NurVarName(Feld^.VarName[Var_num]))) = gross(NurVarName(e_s^.st.ybez))) and (gross(NurVarName(e_s^.st.ybez)) <> '') then
    begin
      e_s^.st.zeiger_y := Var_num;
      gef := True;
      {%PK4}
      IndNr := GetIndexNr(e_s^.st.ybez);
      Feld^.Indexstring_to_Array(e_s^.st.ybez, dims);
      Feld^.Get_Indexlist_by_Varnum(Var_num, d2);
      if (IndNr > 0) then dims[IndNr] := d2[IndNr];
      e_s^.st.zeiger_auf_y := Feld^.Zeiger_Auf_ArrayValue(Var_num, dims);
      for pz := 0 to reihe^.Count - 1 do zeiginit(pelt_item(reihe^.items[pz]));
      {}
    end;
  until gef or (Var_num >= Variable_MaxAnzahl);
  if not (gef) then 
	begin
    e_s^.st.zeiger_y := 0;
    e_s^.st.zeiger_auf_y := NIL;
    for pz := 0 to reihe^.Count - 1 do zeiginit_nil(pelt_item(reihe^.items[pz]));
  end;

  {jetzt f¸r Anzahl_Elemente:}
  Var_num := 0;
  gef := False;
  repeat
    inc(Var_num);
    if (gross(trim(NurVarName(Feld^.VarName[Var_num]))) = gross(NurVarName(Element_Anzahlbez))) and (gross(NurVarName(element_anzahlbez)) <> '') then
    begin
      {e_s^.st.zeiger_y := Var_num;    }
      gef := True;
      {%PK4}
      IndNr := GetIndexNr(Element_Anzahlbez);
      Feld^.Indexstring_to_Array(Element_Anzahlbez, dims);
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
end;{TElement_Reihe.Zeigerinit}


procedure TElement_Reihe.Element_hinzufuegen(Anz_Elte: Byte);
var 
  elo, i, item, neu_anz, pz: Integer;
  dxx, dyy: Real48;
  Pos1, Pos2: TPoint;
  P0, pp: PElt_Item;
  procedure fit_reihe1(P: PElt_Item);
  begin
    item := item + 1;
    if item > 0 then
    begin
      P^.s_sR^.st_R.pos_.x := round(p0^.s_sR^.st_R.pos_.x + dxx * (item) / neu_anz);
      P^.s_sR^.st_R.pos_.y := round(p0^.s_sR^.st_R.pos_.y + dyy * (item) / neu_anz);
      P^.e_sR^.st_R.pos_.x := round(p0^.e_sR^.st_R.pos_.x + dxx * (item) / neu_anz);
      P^.e_sR^.st_R.pos_.y := round(p0^.e_sR^.st_R.pos_.y + dyy * (item) / neu_anz);
      P^.s_sR^.st_R.posr_.x := P^.s_sR^.st_R.pos_.x;
      P^.s_sR^.st_R.posr_.y := P^.s_sR^.st_R.pos_.y;
      P^.e_sR^.st_R.posr_.x := P^.e_sR^.st_R.pos_.x;
      P^.e_sR^.st_R.posr_.y := P^.e_sR^.st_R.pos_.y;
    end;
  end;
begin{TElement_Reihe.Element_hinzuf¸gen}
  {  Pp:=Reihe^.at(Element_Anzahl-1);}
{  dxx:=P^.s_sR^.st_R.pos_.x - startpos.x;
  dyy:=P^.s_sR^.st_R.pos_.y - startpos.y;}
  neu_anz := 0;
  dxx := reihe_endpos.x - startpos.x;
  dyy := reihe_endpos.y - startpos.y;
  elo := Element_Anzahl - 1;
  neu_anz := Element_Anzahl + Anz_Elte - 1;
  item := -1;
  P0 := Reihe^.at(0);
  for pz := 0 to reihe^.Count - 1 do fit_reihe1(pelt_item(reihe^.items[pz]));
  {  if elo=0 then begin elo:=1; dxx:=xAbstand; dyy:=yAbstand; end;}
  for i := 1 to Anz_Elte do 
  begin
{     Pos1.x:=startpos.x + round(dxx/elo*Element_Anzahl);
     Pos1.y:=startpos.y + round(dyy/elo*Element_Anzahl);
     Pos2.x:=endpos.x + round(dxx/elo*Element_Anzahl);
     Pos2.y:=endpos.y + round(dyy/elo*Element_Anzahl);}

    // vor ƒnderung vom 1.5.2000:
    Pos1.x := startpos.x + round(dxx * Element_Anzahl / neu_anz);
    Pos1.y := startpos.y + round(dyy * Element_Anzahl / neu_anz);
    Pos2.x := endpos.x + round(dxx * Element_Anzahl / neu_anz);
    Pos2.y := endpos.y + round(dyy * Element_Anzahl / neu_anz);

    Element_Anzahl := Element_Anzahl + 1;
    Reihe^.insert(new(PElt_Item, INIT(Element_Anzahl, Pos1, Pos2, l_farbe, f_farbe, markiert)));
  end;

  element_anzahl_neu := element_anzahl;{&SB72: neu}
end;{TElement_Reihe.Element_hinzuf¸gen}

procedure TElement_Reihe.Element_loeschen(Anz_Elte: Byte);
var 
  dxx, dyy: Real48;
  i, item, neu_anz, pz: Integer;
  Pos1, Pos2: TPoint;
  P0: PElt_Item;
  procedure fit_reihe1(P: PElt_Item);
  begin
    item := item + 1;
    if item > 0 then
    begin
      P^.s_sR^.st_R.pos_.x := round(p0^.s_sR^.st_R.pos_.x + dxx * (item{+1}) / neu_anz);
      P^.s_sR^.st_R.pos_.y := round(p0^.s_sR^.st_R.pos_.y + dyy * (item{+1}) / neu_anz);
      P^.e_sR^.st_R.pos_.x := round(p0^.e_sR^.st_R.pos_.x + dxx * (item{+1}) / neu_anz);
      P^.e_sR^.st_R.pos_.y := round(p0^.e_sR^.st_R.pos_.y + dyy * (item{+1}) / neu_anz);
      P^.s_sR^.st_R.posr_.x := P^.s_sR^.st_R.pos_.x;
      P^.s_sR^.st_R.posr_.y := P^.s_sR^.st_R.pos_.y;
      P^.e_sR^.st_R.posr_.x := P^.e_sR^.st_R.pos_.x;
      P^.e_sR^.st_R.posr_.y := P^.e_sR^.st_R.pos_.y;
    end;
  end;
begin{TElement_Reihe.Element_loeschen}
  for i := 1 to Anz_Elte do if (Element_Anzahl > 0) then 
		begin
      Element_Anzahl := Element_Anzahl - 1;
      {Reihe^.AtDelete(Element_Anzahl);}
      Reihe^.Free(Reihe^.at(Element_Anzahl));
    end;
  {  P0:=Reihe^.at(Element_Anzahl-1);}
  P0 := Reihe^.at(0);
  dxx := reihe_endpos.x - startpos.x;
  dyy := reihe_endpos.y - startpos.y;
  neu_anz := Element_Anzahl - 1{+Anz_Elte};
  item := -1;
  for pz := 0 to reihe^.Count - 1 do fit_reihe1(pelt_item(reihe^.items[pz]));

  element_anzahl_neu := element_anzahl;{&SB72: neu}
end;{TElement_Reihe.Element_loeschen}

procedure TElement_Reihe.Element_Anzahl_aendern(Anz_Elte: Integer);
begin
	if Anz_Elte > 0 then Element_hinzufuegen(Anz_Elte);
	if Anz_Elte < 0 then Element_loeschen(-Anz_Elte);
end;

procedure TElement_Reihe.Element_Kopieren(var P: PElement);
var
	Elem: PElement_Reihe;
begin
	Elem := new(PElement_Reihe, Init(startpos, endpos, l_farbe, f_farbe, True, fparent));
	inherited Element_Kopieren(PElement(Elem));
	Elem^.es_markiert := False;

	if True{es_s^.st.typ in [absolut,relativ]} then Elem^.es_s^.st := es_s^.st
	else
	begin
		Elem^.es_s^.st.typ := fixiert;
		Elem^.es_s^.st.xbez := es_s^.st.xbez;
		Elem^.es_s^.st.ybez := es_s^.st.ybez;
		Elem^.es_s^.st.f_x := es_s^.st.f_x;
		Elem^.es_s^.st.f_y := es_s^.st.f_y;
		Elem^.es_s^.st.f_xb := es_s^.st.f_xb;
		Elem^.es_s^.st.f_yb := es_s^.st.f_yb;
	end;

	Elem^.vektorkette := vektorkette;
	Elem^.Leitelement := Leitelement;
	Elem^.liniendicke := liniendicke;
	Elem^.winkel_summe := winkel_summe;
	Elem^.reihe_endpos := Reihe_endpos;

	Elem^.Element_Anzahlbez := Element_Anzahlbez;
	if vektorkette then
	begin
		Elem^.Element_Anzahl_aendern(1);
		Elem^.Element_Anzahl_aendern(-1);
	end
	else
	begin
		Elem^.Element_Anzahl_aendern(1 - Elem^.Element_Anzahl);
		Elem^.Element_Anzahl_aendern(Element_Anzahl - 1);
	end;
	P := Elem;
end;



procedure TElement_Reihe.Pruefe_Aenderung(ausschneid_index, anz: Integer);
begin{PruefeAenderung}
	inherited Pruefe_Aenderung(ausschneid_index, anz);
	if (es_s^.st.typ = referenz) then if (es_s^.st.ref_index = ausschneid_index) then es_s^.st.ref_index := anz;
//		else if (es_s^.st.ref_index > ausschneid_index) then es_s^.st.ref_index := es_s^.st.ref_index - 1;

	if (es_s^.st.typ = absolut) and (es_s^.st.xskaltyp in [Graph, Balken]) then if (es_s^.st.xfenster = ausschneid_index) then es_s^.st.xfenster := anz;
//		else if (es_s^.st.xfenster > ausschneid_index) then es_s^.st.xfenster := es_s^.st.xfenster - 1;

	if (es_s^.st.typ = absolut) and (es_s^.st.yskaltyp in [Graph, Balken]) then if (es_s^.st.yfenster = ausschneid_index) then es_s^.st.yfenster := anz;
//		else if (es_s^.st.yfenster > ausschneid_index) then es_s^.st.yfenster := es_s^.st.yfenster - 1;


{      IF (es_s^.st.typ = referenz) and
				 (es_s^.st.ref_index > ausschneid_index)
			THEN es_s^.st.ref_index := es_s^.st.ref_index-1
			ELSE
			IF (es_s^.st.typ = referenz) and
         (es_s^.st.ref_index = ausschneid_index)
      THEN es_s^.st.ref_index := anz;}
end;{PruefeAenderung}

procedure TElement_Reihe.Pruefe_Aenderung_nh(ausschneid_index, anz: Integer);
begin{Pruefe_Aenderung_nh}
  inherited Pruefe_Aenderung_nh(ausschneid_index, anz);
	if (es_s^.st.typ = referenz) then if (es_s^.st.ref_index = ausschneid_index) then es_s^.st.ref_index := anz;
//    else if (es_s^.st.ref_index < ausschneid_index) then es_s^.st.ref_index := es_s^.st.ref_index + 1;

	if (es_s^.st.typ = absolut) and (es_s^.st.xskaltyp in [Graph, Balken]) then if (es_s^.st.xfenster = ausschneid_index) then es_s^.st.xfenster := anz;
//    else if (es_s^.st.xfenster < ausschneid_index) then es_s^.st.xfenster := es_s^.st.xfenster + 1;

	if (es_s^.st.typ = absolut) and (es_s^.st.yskaltyp in [Graph, Balken]) then if (es_s^.st.yfenster = ausschneid_index) then es_s^.st.yfenster := anz;
//    else if (es_s^.st.yfenster < ausschneid_index) then es_s^.st.yfenster := es_s^.st.yfenster + 1;

{      IF (es_s^.st.typ = referenz) and
         (es_s^.st.ref_index < ausschneid_index)
      THEN es_s^.st.ref_index := es_s^.st.ref_index+1
      ELSE
      IF (es_s^.st.typ = referenz) and
         (es_s^.st.ref_index = ausschneid_index)
      THEN es_s^.st.ref_index := anz;}
end;{Pruefe_Aenderung_nh}

procedure TElement_Reihe.verschiebe_in_liste(anzahl: Integer);
begin
  inherited verschiebe_in_liste(anzahl);
  if (es_s^.st.typ = referenz) and
    (es_s^.st.ref_index < anzahl) then es_s^.st.ref_index := es_s^.st.ref_index + 1;
end;

procedure TElement_Reihe.Element_kopie_1(ausschneid: Integer;
  var save_index_s, save_index_e, save_index_es: Integer);
begin
  inherited Element_kopie_1(ausschneid, save_index_s, save_index_e, save_index_es);
  if (es_s^.st.typ = referenz) and
    (es_s^.st.ref_index > ausschneid) then save_index_es := es_s^.st.ref_index - 1;
end;

procedure Telement_Reihe.Element_kopie_2(var save_index_s, save_index_e, save_index_es: Integer);
begin
  inherited Element_kopie_2(save_index_s, save_index_e, save_index_es);
  if save_index_es <> -1 then es_s^.st.ref_index := save_index_es;
end;

procedure TElement_Reihe.Element_kopie_3(ausschneid: Integer; var save_index_s, save_index_e, save_index_es: Integer);
begin
  inherited Element_kopie_3(ausschneid, save_index_s, save_index_e, save_index_es);
  if (es_s^.st.typ = referenz) and
    (es_s^.st.ref_index < ausschneid) then save_index_es := es_s^.st.ref_index + 1;
end;

procedure TElement_Reihe.verschiebe_in_liste_2;
begin
  inherited verschiebe_in_liste_2;
  if (es_s^.st.typ = referenz) and
    (es_s^.st.ref_index > 0) then es_s^.st.ref_index := es_s^.st.ref_index + 1;
end;{verschiebe_in_Liste_2}

procedure TElement_Reihe.verbindung_fixiert;
begin
  if s_markiert then s_s^.st.typ := fixiert
  else if e_markiert then e_s^.st.typ := fixiert
  else es_s^.st.typ := fixiert;
end;

procedure TElement_Reihe.setze_fixiert;
begin
  inherited setze_fixiert;
  if es_s^.st.typ = referenz then es_s^.st.typ := fixiert;
end;

procedure TElement_Reihe.verbindung_relativ_set(inhalt: PEigenschaften);
begin{TElement_Reihe.verbindung_relativ}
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
  else if e_markiert then
  begin
    if e_s^.st.typ = relativ then
    begin
      inhalt^.xbez := e_s^.st.xbez;
      inhalt^.ybez := e_s^.st.ybez;
      inhalt^.xfaktor := e_s^.st.f_x;
      inhalt^.yfaktor := e_s^.st.f_y;
    end;
  end
  else if es_markiert then
  begin
    if es_s^.st.typ = relativ then
    begin
      inhalt^.xbez := es_s^.st.xbez;
      inhalt^.ybez := es_s^.st.ybez;
      inhalt^.xfaktor := es_s^.st.f_x;
      inhalt^.yfaktor := es_s^.st.f_y;
    end;
  end;
end;{TElement_Reihe.verbindung_relativ}

procedure TElement_Reihe.verbindung_relativ_get(inhalt: PEigenschaften);
begin{TElement_Reihe.verbindung_relativ_get}
  if s_markiert then
  begin
    s_s^.st.xbez := inhalt^.xbez;
    s_s^.st.ybez := inhalt^.ybez;
    s_s^.st.f_x := inhalt^.xfaktor;
    s_s^.st.f_y := inhalt^.yfaktor;
    s_s^.st.typ := relativ;
  end
  else if e_markiert then
  begin
    e_s^.st.xbez := inhalt^.xbez;
    e_s^.st.ybez := inhalt^.ybez;
    e_s^.st.f_x := inhalt^.xfaktor;
    e_s^.st.f_y := inhalt^.yfaktor;
    e_s^.st.typ := relativ;
  end
  else if es_markiert then
  begin
    es_s^.st.xbez := inhalt^.xbez;
    es_s^.st.ybez := inhalt^.ybez;
    es_s^.st.f_x := inhalt^.xfaktor;
    es_s^.st.f_y := inhalt^.yfaktor;
    es_s^.st.typ := relativ;
  end;
end;{TElement_Reihe.verbindung_relativ_get}

procedure TElement_Reihe.verbindung_absolut_set(inhalt: PEigenschaften);
begin{TElement__Reihe.verbindung_absolut_set}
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
  end
  else
  begin
    if es_s^.st.typ = absolut then
    begin
      inhalt^.xbez := es_s^.st.xbez;
      inhalt^.ybez := es_s^.st.ybez;
      inhalt^.xfaktor := es_s^.st.f_x;
      inhalt^.yfaktor := es_s^.st.f_y;

      inhalt^.xskal := es_s^.st.xskal;
      inhalt^.xskaltyp := es_s^.st.xskaltyp;
			inhalt^.xgraphbez_x := es_s^.st.xgraphbez_x;
      inhalt^.xgraphbez_y := es_s^.st.xgraphbez_y;

      inhalt^.yskal := es_s^.st.yskal;
      inhalt^.yskaltyp := es_s^.st.yskaltyp;
      inhalt^.ygraphbez_x := es_s^.st.ygraphbez_x;
      inhalt^.ygraphbez_y := es_s^.st.ygraphbez_y;
    end;
  end;
end;{TElement_Reihe.verbindung_absolut_set}

procedure TElement_Reihe.verbindung_absolut_get(inhalt: PEigenschaften; var ppos: PPosition);
begin{TElement_Reihe.verbindung_absolut_get}
  if s_markiert then ppos := s_s
  else if e_markiert then ppos := e_s
  else if es_markiert then ppos := es_s
  else ppos := NIL;
end;{TElement_Reihe.verbindung_absolut_get}

procedure TElement_Reihe.Verbindung_mitbewegen;
begin
  if s_markiert then s_s^.st.typ := mitbewegen 
  else if e_markiert then e_s^.st.typ := mitbewegen 
  else es_s^.st.typ := mitbewegen
end;

procedure TElement_Reihe.verbindung_referenz(bezug_index: Integer; bezug_punkt: TVerb_punkt);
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
  end
  else if es_markiert then
  begin
    es_s^.st.typ := referenz;
    es_s^.st.ref_index := bezug_index;
    es_s^.st.ref_punkt := bezug_punkt;
  end;
end;

procedure TElement_Reihe.verbindung_bezug(var bezug_punkt: TVerb_punkt);
begin
  if s_markiert then bezug_punkt := startp
  else if e_markiert then bezug_punkt := endp
  else bezug_punkt := reihe_endp;
end;

procedure TElement_Reihe.Nullpunkt_ist_gewaehlt(position_1, position_2: TPoint);
  {var pos_es:TPoint;}
begin
  {inherited Nullpunkt_ist_gewaehlt(position_1,position_2);}
  if s_markiert then
  begin
    s_s^.st.null := l2s(position_1);
    s_s^.st.null_noch_setzen := False;
  end
  else if e_markiert then
  begin
    e_s^.st.null := l2s(position_2);
    e_s^.st.null_noch_setzen := False;
  end
  else if es_markiert then
  begin
{    pos_es:=position_1;
    pos_es.x:=pos_es.x+100;     }
    {    es_s^.st.null := pos_es;}
    es_s^.st.null := l2s(position_1);
    es_s^.st.null_noch_setzen := False;
  end;
end;

procedure TElement_Reihe.Pruefe_Aenderung_2(ausschneid_index: Integer);
begin{TElement_Reihe.Pruefe_Aenderung_2}
	inherited Pruefe_Aenderung_2(ausschneid_index);
  if (es_s^.st.typ = referenz) and
    (es_s^.st.ref_index = ausschneid_index) then es_s^.st.typ := fixiert;

  if (es_s^.st.typ = referenz) and
    (es_s^.st.ref_index > ausschneid_index) then es_s^.st.ref_index := es_s^.st.ref_index - 1;

  if (es_s^.st.typ = absolut) then
  begin
    if (es_s^.st.xskaltyp in [Graph, Balken]) then if es_s^.st.xfenster = ausschneid_index then
      begin
        es_s^.st.typ := fixiert;
        es_s^.st.xskaltyp := nicht;
        es_s^.st.yskaltyp := nicht;
      end
      else if es_s^.st.xfenster > ausschneid_index then es_s^.st.xfenster := es_s^.st.xfenster - 1;
    if (es_s^.st.yskaltyp in [Graph, Balken]) then if es_s^.st.yfenster = ausschneid_index then
      begin
        es_s^.st.typ := fixiert;
        es_s^.st.xskaltyp := nicht;
        es_s^.st.yskaltyp := nicht;
      end
      else if es_s^.st.yfenster > ausschneid_index then es_s^.st.yfenster := es_s^.st.yfenster - 1;
  end;
end;{TElement_Reihe.Pruefe_Aenderung_2}

procedure TElement_Reihe.Zeichne_Verbindung(DC: HDC; liste: PCollectionx);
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
    bezug := liste^.at(s_s^.st.ref_index);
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
    bezug := liste^.at(e_s^.st.ref_index);
    bezug^.get_bezugpos(bezugpos, e_s^.st.ref_punkt);
    x2 := bezugpos.x;
    y2 := bezugpos.y;
    Moveto(DC, x1, y1);
		lineto(DC, x2, y2);
  end;

  {Jetzt Reihe_Endpos:}
  if es_s^.st.typ = referenz then
  begin
    x1 := Reihe_endpos.x;
    y1 := Reihe_endpos.y;
    bezug := liste^.at(es_s^.st.ref_index);
    bezug^.get_bezugpos(bezugpos, es_s^.st.ref_punkt);
    x2 := bezugpos.x;
    y2 := bezugpos.y;
    Moveto(DC, x1, y1);
    lineto(DC, x2, y2);
  end;
end;

procedure TElement_Reihe.get_bezugpos(var bezugpos: TPoint; ref_punkt: TVerb_punkt);
begin
  if ref_punkt = startp then bezugpos := startpos 
  else if ref_punkt = endp then bezugpos := endpos 
  else if ref_punkt = Reihe_endp then bezugpos := Reihe_endpos;
end;

procedure TElement_Reihe.setze_referenz(liste: PCollectionx);
var 
  ziel: Pelement;
	vpos: PPoint;
begin{setze_referenz}
  inherited setze_referenz(liste);
  if (es_s^.st.typ = referenz) or ((es_s^.st.typ = absolut) and not es_s^.st.null_noch_setzen and (es_s^.st.ref_index <> -1)) then
  begin{Reihe_endpos referenziert}
    ziel := liste^.at(es_s^.st.ref_index);
    ziel^.setze_referenz_2(es_s^.st.ref_punkt, vpos);
    begin{Referenz auf punkt von ziel}
      es_s^.st.ref_dx := reihe_endpos.x - vpos^.x;
      es_s^.st.ref_dy := reihe_endpos.y - vpos^.y;
      es_s^.st.zeiger_ref := vpos;
    end{referenz auf punkt von ziel}
  end;{Reihe_endpos referenziert}
end;{setze_referenz}


procedure TElement_Reihe.setze_referenz_2(ref_p: TVerb_punkt; var vpos: PPoint);
begin{setze_referenz_2}
  if ref_p = startp then vpos := @startpos 
  else if ref_p = endp then vpos := @endpos 
  else if ref_p = reihe_endp then vpos := @reihe_endpos 
  else vpos := NIL;
end;{setze_referenz_2}

procedure TElement_Reihe.Skalierung_pos(Fall: Byte; var Skal_pos: PPosition);
begin
  if Fall = 1 then Skal_pos := s_s 
	else if Fall = 2 then Skal_pos := es_s
  else if Fall = 3 then Skal_pos := e_s 
  else Skal_pos := NIL;
end;



{ *********************** }
{ *    TVektor_Reihe    * }
{ *********************** }

constructor TVektor_Reihe.INIT(Position1, Position2: Tpoint; lfarb, ffarb: TcoloR; markiert_: Boolean; nparent: TForm);
begin
  Telement_Reihe.INIT(Position1, Position2, lfarb, ffarb, markiert_, nparent);
  typ := ed_vektor_Reihe;
  L_SS := False;
  L_FF := False;
  L_SS_breite := 1;
  L_FF_breite := 1;
  L_SS_farbe := f_schwarz;
  L_FF_farbe := f_schwarz;
  res_vek := False;
  res_vek_breite := 1;
  res_vek_farbe := f_schwarz;
  Fuss := True;
  Spitze := True;
  horizontal_gespiegelt := False;
	vertikal_gespiegelt := False;
  inc(rv_zaehler);
  bitmap_nr := rv_zaehler;
  bild_datei := '';
  bild_dc := 0;
  in_hintergrund_zeichnen := False;

(* es_s.st.null_noch_setzen:=false;
 es_s.st.typ:=absolut;
 es_s.st.ref_index:=tgedit(fparent).liste.count;
 es_s.st.ref_punkt:=startp;
 es_s.st.zeiger_ref:=@startpos;
 es_s.st.null:=l2s(startpos);*)
end;

destructor TVektor_Reihe.done;
begin
  if (bild_datei <> '') and (bild_dc <> 0) then
  begin
    bild.Free;
    datei_loeschen(td + '\rv' + stri(bitmap_nr) + '.tmp');
	end;
	inherited;
end;

procedure TVektor_Reihe.maske_erstellen;
var
	scr: hdc;
	px, py: Longint;
	pcolor: TcoloR;
begin
	scr := getdc(fparent.handle);
	if fileexists(td + '\rv' + stri(bitmap_nr) + '.tmp') then
	begin
		entkomprimiere(td + '\rv' + stri(bitmap_nr) + '.tmp', td + '\rv____.bmp');
		bild.loadfromfile(td + '\rv____.bmp');
		bild.PixelFormat := pf32bit;
		bild_breite := bild.Width;
		bild_hoehe := bild.Height;
		bild_dc := bild.canvas.handle;
		datei_loeschen(td + '\rv____.bmp');
	end;
	releasedc(fparent.handle, scr);
end;

procedure TVektor_Reihe.spiegeln(horizontal, vertikal: Boolean);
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

procedure TVektor_Reihe.Zeichne_L(DC: HDC);
var 
  p1_alt, p2_alt: TPoint;
  i: Integer;{&CK2c:neue Variable}
  procedure l_zeichne(P: PElt_Item);
  begin
    if (Reihe^.IndexOf(P) > 0) then
    begin
      if (L_FF_breite > 0) and L_FF then Zeichne_Linie(DC, p1_alt, P^.s_sR^.st_R.pos_, L_FF_breite, L_FF_farbe);
      if (L_SS_breite > 0) and L_SS then Zeichne_Linie(DC, p2_alt, P^.e_sR^.st_R.pos_, L_SS_breite, L_SS_farbe);
    end;
    p1_alt := P^.s_sR^.st_R.pos_;
    p2_alt := P^.e_sR^.st_R.pos_;
  end;
begin
  if (L_SS or L_FF) and ((L_SS_breite > 0) or (L_FF_breite > 0)) then {reihe^.ForEach(@l_zeichne);} for i := 0 to Element_Anzahl_Neu - 1 do l_zeichne(reihe^.items[i]);{&CK2d:selektiverer Aufruf}
end;

procedure TVektor_Reihe.Loesche_L(DC: HDC);
var 
  p1_alt, p2_alt: TPoint;
  pz: Integer;
  procedure l_zeichne(P: PElt_Item);
  begin
    if (Reihe^.IndexOf(P) > 0) then
    begin
      if (L_FF_breite > 0) and (L_FF) then Zeichne_Linie(DC, p1_alt, P^.s_sR^.st_R.pos_, L_FF_breite, f_weiss);
      if (L_SS_breite > 0) and (L_SS) then Zeichne_Linie(DC, p2_alt, P^.e_sR^.st_R.pos_, L_SS_breite, f_weiss);
    end;
    p1_alt := P^.s_sR^.st_R.pos_;
    p2_alt := P^.e_sR^.st_R.pos_;
  end;
begin
  if (L_SS or L_FF) and ((L_SS_breite > 0) or (L_FF_breite > 0)) then for pz := 0 to reihe^.Count - 1 do l_zeichne(pelt_item(reihe^.items[pz]));
end;

procedure TVektor_Reihe.Zeichne_res_vek(DC: HDC);
var 
  p1, p2: TPoint;
begin
  if vektorkette and res_vek then
  begin
    temp_liniendicke := res_vek_breite;
    p1 := PElt_Item(Reihe^.at(0))^.s_sR^.st_R.pos_;
		p2 := PElt_Item(Reihe^.at(Element_Anzahl_neu - 1))^.e_sR^.st_R.pos_;{&CK2e:jetzt ELEMENT_ANZAHL_NEU}
{   p1.x:=p1.x+2;
		 p1.y:=p1.y+2;
		 p2.x:=p2.x+2;
		 p2.y:=p2.y+2;
	 } Zeichne_Vektor(DC, p1, p2, res_vek_breite, res_vek_farbe, Fuss, Spitze);
  end;
end;

procedure TVektor_Reihe.Loesche_res_vek(DC: HDC);
var 
  p1, p2: TPoint;
begin
  if vektorkette and res_vek then
  begin
    p1 := PElt_Item(Reihe^.at(0))^.s_sR^.st_R.pos_;
    p2 := PElt_Item(Reihe^.at(Element_Anzahl_neu - 1))^.e_sR^.st_R.pos_;{&CK2f:jetzt ELEMENT_ANZAHL_NEU}
{     p1.x:=p1.x+2;
		 p1.y:=p1.y+2;
     p2.x:=p2.x+2;
     p2.y:=p2.y+2;
 } Zeichne_Vektor(DC, p1, p2, res_vek_breite, f_weiss, Fuss, Spitze);
  end;
end;

procedure TVektor_Reihe.Zeichne_res_vek_animation(DC: HDC);
var 
	p1, p2: TPoint;
begin
  if res_vek then
  begin
    p1 := PElt_Item(Reihe^.at(0))^.s_sR^.st_R.pos_;
    p2 := PElt_Item(Reihe^.at(Element_Anzahl_neu - 1))^.e_sR^.st_R.pos_;
    Zeichne_Vektor(DC, p1, p2, res_vek_breite, res_vek_farbe, Fuss, Spitze);
  end;
end;

procedure TVektor_Reihe.Loesche_res_vek_animation(DC: HDC);
var 
  p1, p2: TPoint;
begin
  if res_vek then
  begin
    p1 := PElt_Item(Reihe^.at(0))^.s_sR^.st_R.puffer;
    p2 := PElt_Item(Reihe^.at(Element_Anzahl_puffer - 1))^.e_sR^.st_R.puffer;
    Zeichne_Vektor(DC, p1, p2, res_vek_breite, f_weiss, Fuss, Spitze);
  end;
end;

procedure TVektor_Reihe.Zeichnen(DC: HDC);
var 
  i: Integer;{&CK2g:neue Variable}
	zwischenbild: tbitmap;
	tempcanvas: tcanvas;
	procedure zeichne(P: PElt_Item);
	begin
		if l_farbe <> f_weiss then Zeichne_vektor(DC, P^.s_sR^.st_R.pos_, P^.e_sR^.st_R.pos_, liniendicke, l_farbe, Fuss, Spitze);

		if (bild_datei <> '') and (bild_dc <> 0) then
		begin
			TransparentBitBltEx(Bild.Canvas.Handle, dc, Rect(0, 0, Bild_Breite, Bild_Hoehe), Rect(P^.e_sR^.st_R.pos_.x + xoffset, P^.e_sR^.st_R.pos_.y + yoffset, P^.e_sR^.st_R.pos_.x + xoffset + Bild_Breite, P^.e_sR^.st_R.pos_.y + yoffset + Bild_Hoehe), clWhite);
(*			if pakmaform.global_zwischenspeichern then
			begin
				if dc = tgedit(fparent).hintergrund_canvas.handle then tempcanvas := tgedit(fparent).hintergrund_canvas
				else tempcanvas := tgedit(fparent).animations_canvas;
				tempcanvas.copymode := srcand;
				tempcanvas.draw(P^.e_sR^.st_R.pos_.x + xoffset, P^.e_sR^.st_R.pos_.y + yoffset, );
				tempcanvas.copymode := srcinvert;
				tempcanvas.draw(P^.e_sR^.st_R.pos_.x + xoffset, P^.e_sR^.st_R.pos_.y + yoffset, bild);
				tempcanvas.copymode := srccopy;
			end
			else
			begin
				tempcanvas := fparent.canvas;
				zwischenbild := tbitmap.Create;
				zwischenbild.Width := bild_breite;
				zwischenbild.Height := bild_hoehe;
				zwischenbild.canvas.copyrect(rect(0,0,bild_breite, bild_hoehe), tempcanvas, rect(P^.e_sR^.st_R.pos_.x + xoffset, P^.e_sR^.st_R.pos_.y + yoffset,
					P^.e_sR^.st_R.pos_.x + xoffset + bild_breite, P^.e_sR^.st_R.pos_.y +
					yoffset + bild_hoehe));
				zwischenbild.canvas.copymode := srcand;
				zwischenbild.canvas.draw(0,0,maske);
				zwischenbild.canvas.copymode := srcinvert;
				zwischenbild.canvas.draw(0,0,bild);
				zwischenbild.canvas.copymode := srccopy;
				tempcanvas.draw(P^.e_sR^.st_R.pos_.x + xoffset, P^.e_sR^.st_R.pos_.y + yoffset, zwischenbild);
				zwischenbild.Free;
			end;*)
		end;
	end;
begin{Zeichen}
	if not sichtbar then exit;

  temp_linienmuster := linienmuster;
  temp_liniendicke := liniendicke;


  zeichne_L(DC);
	temp_linienmuster := linienmuster;
	temp_liniendicke := liniendicke;

	{reihe^.ForEach(@zeichne);} for i := 0 to Element_Anzahl_Neu - 1 do zeichne(reihe^.at(i));{&CK2h:selektiverer Aufruf}
  zeichne_res_vek(DC);
	if markiert then zeichne_marken(DC);
	if s_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_s);
	if e_nullpunkt.markiert then zeichne_nullpunkt(dc, nur_e);
end;{Zeichnen}

procedure TVektor_Reihe.Loeschen(DC: HDC);
var 
  pz: Integer;
  procedure loesche(P: PElt_Item);
  begin
    if l_farbe <> f_weiss then Zeichne_vektor(DC, P^.s_sR^.st_R.pos_, P^.e_sR^.st_R.pos_, liniendicke, f_weiss, Fuss, Spitze);

    if (bild_datei <> '') and (bild_dc <> 0) then
    begin
      if not pakmaform.global_zwischenspeichern then
      begin
        fparent.canvas.copymode := whiteness;
				fparent.canvas.draw(P^.e_sR^.st_R.pos_.x + xoffset, P^.e_sR^.st_R.pos_.y + yoffset, bild);
        fparent.canvas.copymode := srccopy;
      end;
    end;
  end;
begin{Loeschen}
  if not sichtbar then exit;

  Loesche_L(DC);
  Loesche_res_vek(DC);
  for pz := 0 to reihe^.Count - 1 do loesche(pelt_item(reihe^.items[pz]));
  { if markiert then} 
  begin{writeln('markiert');}
    loesche_marken(DC);
  end;
end;{Loeschen}



{Procedure TVektor_Reihe.Zeichnen(DC :HDC);
var i :integer;
    startpos2,
    endpos2   :TPoint;}
{Routine muﬂ sich die Variableninhalte selbst
 beschaffen (startpos, endpos f¸r Reihenelemente)}
{begin }{Zeichen}
{ for i:= 0 to Element_Anzahl-1 do begin
  startpos2:=Reihe^.At(i).s_sR^.st_R.pos_;
  endpos2:=Reihe^.At(i).e_sR^.st_R.pos_;
  zeichne_vektor(DC,Startpos2,endpos2,lfarbe);
  if At(i).markiert then zeichne_marken(DC);
  end;
  end;
end;} {Zeichnen}

{Procedure TVektor_Reihe.Loeschen(DC :HDC);
     procedure loesche(P:PElt_Item);far;
     var s_pos,e_pos :TPoint;
     begin
       s_pos:=s_sR^.st_R.pos_;
       e_pos:=e_sR^.st_R.pos_;
       zeichne_vektor(DC,s_pos,e_pos,f_weiss);
			 if s_sR^.st_R.markiert then l_marke(DC,s_pos.x,s_pos.y);
			 if e_sR^.st_R.markiert then l_marke(DC,e_pos.x,e_pos.y);
     end;
var alterstift,
    stift : Hpen;
    i :integer;
begin
 reihe^.ForEach(@loesche);
end;  }

procedure TVektor_Reihe.zeichne_animation(DC: HDC);
var 
  p1_alt, p2_alt, p1_puffer, p2_puffer: TPoint;
  Elt, pz: Integer;
(*      procedure Animiere_Loesche(P:PElt_Item);far;
      begin
{        if not((P^.s_sR^.st_R.typ = fixiert) and (P^.e_sR^.st_R.typ = fixiert)) then}
        Elt:=Elt+1;
        if not((s_s^.st.typ = fixiert) and (e_s^.st.typ = fixiert)) then
          begin
{            if  (Reihe^.IndexOf(P)>0) then}
            if  (Elt>1) and (Elt<=Element_Anzahl_Puffer) then
              begin
              if (L_FF_breite>0) and L_FF then
                 Zeichne_Linie(DC,p1_puffer,P^.s_sR^.st_R.puffer,L_FF_breite,f_weiss);
              if (L_SS_breite>0) and L_SS then
                 Zeichne_Linie(DC,p2_puffer,P^.e_sR^.st_R.puffer,L_SS_breite,f_weiss);
							end;

          if l_farbe<>f_weiss then
          Zeichne_vektor(DC,P^.s_sR^.st_R.puffer,P^.e_sR^.st_R.puffer,liniendicke,f_weiss,Fuss,Spitze);

          p1_puffer:=P^.s_sR^.st_R.puffer;
          p2_puffer:=P^.e_sR^.st_R.puffer;
          end;
      end;

      procedure Animiere_Zeichne_L(P:PElt_Item);far;
      begin
{        if not((P^.s_sR^.st_R.typ = fixiert) and (P^.e_sR^.st_R.typ = fixiert)) then}
        if not((s_s^.st.typ = fixiert) and (e_s^.st.typ = fixiert)) then
          begin
            if  (Reihe^.IndexOf(P)>0) then
              begin
              if (L_FF_breite>0) and L_FF then
                 Zeichne_Linie(DC,p1_alt,P^.s_sR^.st_R.pos_,L_FF_breite,L_FF_farbe);
              if (L_SS_breite>0) and L_SS then
                 Zeichne_Linie(DC,p2_alt,P^.e_sR^.st_R.pos_,L_SS_breite,L_SS_farbe);
              end;
          p1_alt:=P^.s_sR^.st_R.pos_;
          p2_alt:=P^.e_sR^.st_R.pos_;
          end;
      end;                                                 *)
  procedure Animiere_Zeichne(P: PElt_Item);
	begin
    {        if not((P^.s_sR^.st_R.typ = fixiert) and (P^.e_sR^.st_R.typ = fixiert)) then}
    Elt := Elt + 1;
    if not ((s_s^.st.typ = fixiert) and (e_s^.st.typ = fixiert)) then
    begin
      {            if  (Reihe^.IndexOf(P)>0) and not(vektorkette) then}
      if not (Stempeln and stempel_ein_glob) then if not (vektorkette) and (Elt > 1) and (Elt <= Element_Anzahl_puffer) then
        begin
          if (L_FF_breite > 0) and L_FF then Zeichne_Linie(DC, p1_puffer, P^.s_sR^.st_R.puffer, L_FF_breite, f_weiss);
          if (L_SS_breite > 0) and L_SS then Zeichne_Linie(DC, p2_puffer, P^.e_sR^.st_R.puffer, L_SS_breite, f_weiss);
        end;

      if not (Stempeln and stempel_ein_glob) then if (l_farbe <> f_weiss) and (Elt <= Element_Anzahl_puffer) then
          Zeichne_vektor(DC, P^.s_sR^.st_R.puffer, P^.e_sR^.st_R.puffer, liniendicke, f_weiss, Fuss, Spitze);

      p1_puffer := P^.s_sR^.st_R.puffer;
      p2_puffer := P^.e_sR^.st_R.puffer;

      {            if  (Reihe^.IndexOf(P)>0) and not(vektorkette) then }
      if not (vektorkette) and (Elt > 1) and (Elt <= Element_Anzahl_neu) then
      begin
        if (L_FF_breite > 0) and L_FF then Zeichne_Linie(DC, p1_alt, P^.s_sR^.st_R.pos_, L_FF_breite, L_FF_farbe);
        if (L_SS_breite > 0) and L_SS then Zeichne_Linie(DC, p2_alt, P^.e_sR^.st_R.pos_, L_SS_breite, L_SS_farbe);
      end;
      p1_alt := P^.s_sR^.st_R.pos_;
      p2_alt := P^.e_sR^.st_R.pos_;
      {}
			if (l_farbe <> f_weiss) and (Elt <= Element_Anzahl_neu) then Zeichne_vektor(DC, P^.s_sR^.st_R.pos_, P^.e_sR^.st_R.pos_, liniendicke, l_farbe, Fuss, Spitze);
    end;
  end;
  procedure zeichne(P: PElt_Item);
  begin
    Elt := Elt + 1;
    {            if  (Reihe^.IndexOf(P)>0) and not(vektorkette) then }
    if not (vektorkette) and (Elt > 1) and (Elt <= Element_Anzahl_neu) then
    begin
      if (L_FF_breite > 0) and L_FF then Zeichne_Linie(DC, p1_alt, P^.s_sR^.st_R.pos_, L_FF_breite, L_FF_farbe);
      if (L_SS_breite > 0) and L_SS then Zeichne_Linie(DC, p2_alt, P^.e_sR^.st_R.pos_, L_SS_breite, L_SS_farbe);
    end;
    p1_alt := P^.s_sR^.st_R.pos_;
    p2_alt := P^.e_sR^.st_R.pos_;
    {}
    if (l_farbe <> f_weiss) and (Elt <= Element_Anzahl_neu) then Zeichne_vektor(DC, P^.s_sR^.st_R.pos_, P^.e_sR^.st_R.pos_, liniendicke, l_farbe, Fuss, Spitze);
  end;
begin{Zeichne_Animation}
  if not ((s_s^.st.typ = fixiert) and (e_s^.st.typ = fixiert)) then
  begin
    Elt := 0;
    {     Zeichne_vektor(DC,startpos,endpos,2,f_violett);}
    if not (Stempeln and stempel_ein_glob) then if (res_vek and vektorkette) then Loesche_res_vek_animation(DC);
{     reihe^.ForEach(@Animiere_Loesche);
     reihe^.ForEach(@Animiere_Zeichne_L);}
    for pz := 0 to reihe^.Count - 1 do animiere_zeichne(pelt_item(reihe^.items[pz]));
    if {not(vektorkette) and}(Element_Anzahl_neu < Element_Anzahl_Puffer) then
		begin
      Elt := 0;
      for pz := 0 to reihe^.Count - 1 do zeichne(pelt_item(reihe^.items[pz]));
    end;
    if (res_vek and vektorkette) then Zeichne_res_vek_animation(DC);
  end;
end;{Zeichne_Animation}

function TVektor_Reihe.Punkt_innerhalb(DC: HDC; Punkt: Tpoint): Byte;
var 
  pp: PElt_Item;
  p_in, abstand: Byte;
  pz: Integer;
  procedure punkt_in(P: PElt_Item);
  begin
    if abstand_p_l(DC, p^.s_sR^.st_R.pos_, p^.e_sR^.st_R.pos_, punkt) <= abstand{2} then
    begin 
      p_in := Reihe^.indexOf(P);
      {writeln('p_in=',p_in);}
    end;
  end;
begin
  p_in := 255;
  abstand := round(liniendicke / 2);
  {if vektorkette then abstand:=abstand+12;}
  for pz := 0 to reihe^.Count - 1 do punkt_in(pelt_item(reihe^.items[pz]));
  if p_in = 255 then Punkt_innerhalb := 255
	else
  begin
    markiert := True;
    {     if not(markiert) then} loesche_marken(DC);
    Punkt_innerhalb := p_in;
    zeichnen(DC);
  end;
end;

procedure TVektor_Reihe.Verschiebe(DC: HDC; dx, dy: Integer; var posi_1, posi_2: TPoint);
var 
  elo: Byte;
  Elt, dxx, dyy, pz: Integer;
  ffit_x, ffit_y: Real48;
  p0, pp, P_vor: PElt_Item;
  procedure Versch_Item(P: PElt_Item);
  begin
    P^.Verschiebe_Item(DC, dx, dy);
  end;
  procedure dehne(P: PElt_Item);
  var 
    dx1, dy1: Integer;
  begin
    Elt := Elt + 1;
    dx1 := startpos.x + round(dxx / (elo + ffit_x) * Elt) - P^.s_sR^.st_R.pos_.x;
    dy1 := startpos.y + round(dyy / (elo + ffit_y) * Elt) - P^.s_sR^.st_R.pos_.y;
    P^.s_sR^.st_R.pos_.x := P^.s_sR^.st_R.pos_.x + dx1;
		P^.s_sR^.st_R.pos_.y := P^.s_sR^.st_R.pos_.y + dy1;
    if (Elt > 0) then P_Vor^.e_sR^.st_R.pos_ := P^.s_sR^.st_R.pos_;
    P_Vor := P;
  end;
begin{Verschieben}
  if not (vektorkette) then inherited Verschiebe(DC, dx, dy, posi_1, posi_2)
  else
  begin
    if markiert then
    begin
      if s_nullpunkt.markiert then
      begin
        s_s^.st.null.x := s_s^.st.null.x + dx;
        s_s^.st.null.y := s_s^.st.null.y + dy;
      end;
      if e_nullpunkt.markiert then
      begin
        es_s^.st.null.x := es_s^.st.null.x + dx;
        es_s^.st.null.y := es_s^.st.null.y + dy;
      end;
      elo := punkt_innerhalb(DC, Posi_1);
      if (elo < 1) or (elo = 255) then
      begin
        loeschen_v(DC);
        startpos.x := startpos.x + dx;
        startpos.y := startpos.y + dy;
        endpos.x := endpos.x + dx;
				endpos.y := endpos.y + dy;
        Elt := -1;
        for pz := 0 to reihe^.Count - 1 do versch_item(pelt_item(reihe^.items[pz]));
        zeichnen_v(DC);
      end
      else if (elo < 255) then 
      begin
        loeschen_v(DC);
        p0 := Reihe^.at(0);
        pp := Reihe^.at(elo);
        dxx := posi_1.x - startpos.x + dx;
        dyy := posi_1.y - startpos.y + dy;
{   dxx:=pp^.s_sR^.st_R.pos_.x - startpos.x + dx;
   dyy:=pp^.s_sR^.st_R.pos_.y - startpos.y + dy;}

        ffit_x := (pp^.e_sR^.st_R.pos_.x - pp^.s_sR^.st_R.pos_.x);
        if ffit_x <> 0 then ffit_x := (posi_1.x - pp^.s_sR^.st_R.pos_.x) / ffit_x;
        ffit_y := (pp^.e_sR^.st_R.pos_.y - pp^.s_sR^.st_R.pos_.y);
        if ffit_y <> 0 then ffit_y := (posi_1.y - pp^.s_sR^.st_R.pos_.y) / ffit_y;
        if ffit_x > ffit_y then ffit_y := ffit_x;
        if ffit_y > ffit_x then ffit_x := ffit_y;

        Elt := -1;
        for pz := 0 to reihe^.Count - 1 do dehne(pelt_item(reihe^.items[pz]));
        p_vor^.e_sR^.st_R.pos_.x := p_vor^.s_sR^.st_R.pos_.x + p0^.e_sR^.st_R.pos_.x - p0^.s_sR^.st_R.pos_.x;
        p_vor^.e_sR^.st_R.pos_.y := p_vor^.s_sR^.st_R.pos_.y + p0^.e_sR^.st_R.pos_.y - p0^.s_sR^.st_R.pos_.y;
        endpos := P_vor^.e_sR^.st_R.pos_;
				zeichnen_v(DC);
      end;
    end;
  end;{else auﬂen}
end;{TVektor_Reihe.Verschieben}

procedure Tvektor_reihe.Verschiebe_cursor(DC: HDC; dx, dy: Integer; var posi_1, posi_2: TPoint; Shift: Boolean);
begin{Verschieben}
  if s_markiert then
  begin
    startpos.x := startpos.x + dx;
    startpos.y := startpos.y + dy;
    ziehen_fit;
  end
  else if es_markiert then
  begin
    reihe_endpos.x := reihe_endpos.x + dx;
    reihe_endpos.y := reihe_endpos.y + dy;
    fit_ganze_reihe
  end
  else if e_markiert then
  begin
    endpos.x := endpos.x + dx;
    endpos.y := endpos.y + dy;
    ziehen_fit;
  end
  else verschiebe(dc, dx, dy, posi_1, posi_2);
end;

(*FUNCTION Tvektor_Reihe.Eigenschaften(Ap:tform) : boolean;
var test,DElt_Anz,Code,Element_anzahl_n :integer;
		wert:real48;
		pp:pointer;
		p0:pElt_Item;
		vektorkette_merk : boolean;
		i:integer;
		tempstring:string;
	PROCEDURE setbreite(ein:tcombobox; var breite:smallint);
		VAR tempstring : string;
		_str : array [0..entry] of char;
		c : word;
		i:integer;
		begin
		 ein.items.clear;
		 for i:=1 to 10 do
			 begin
			 str(i : 2,tempstring);
			 ein.items.add(tempstring);
			 if i=breite then ein.itemindex:=i-1;
			 end;
		 if (breite>10) {or (breite=0)} then
			 begin
			 str(breite : 2,tempstring);
			 ein.items.add(tempstring);
			 ein.itemindex:=ein.items.count-1;
			 end;
		 end;
begin
 vektorkette_merk:=vektorkette;
 eigenschaften := false;

		 d_vektor_reihe.cid_vek_x.items.clear;
		 d_vektor_reihe.cid_vek_y.items.clear;
		 d_vektor_reihe.cid_vek_element_anzahl.items.clear;
		 if e_s^.st.xbez<>'*' then d_vektor_reihe.cid_vek_x.items.add(e_s^.st.xbez);

		 if e_s^.st.ybez<>'*' then d_vektor_reihe.cid_vek_y.items.add(e_s^.st.ybez);

		 if vali(element_anzahlbez)>0 then element_anzahlbez:=stri(element_anzahl);
		 if Element_anzahlbez<>'*' then d_vektor_reihe.cid_vek_element_anzahl.items.add(element_anzahlbez);

	 { Jetzt werden die bekannten Variablen in Combobox geschrieben : }
	 for i:=1 to Variable_MaxAnzahl do
		 begin
		 tempstring := VarlistFeld^.varName[i];     {&CK1:Feldname geÑndert (3x)}
		 if VarlistFeld^.Dimension[i]>1 then tempstring:=VarlistFeld^.Get_IndexList_by_Varname(tempstring);{Indexstring anhÑngen}
		 if tempstring <> '' then
			 begin
			 if isnewitem(d_vektor_reihe.cid_vek_x,tempstring) then d_vektor_reihe.cid_vek_x.items.add(tempstring);
			 if isnewitem(d_vektor_reihe.cid_vek_y,tempstring) then d_vektor_reihe.cid_vek_y.items.add(tempstring);
			 if isnewitem(d_vektor_reihe.cid_vek_element_anzahl,tempstring) then d_vektor_reihe.cid_vek_element_anzahl.items.add(tempstring);
			 end;
		 end;
			 if isnewitem(d_vektor_reihe.cid_vek_x,konstant) then d_vektor_reihe.cid_vek_x.items.add(konstant);
			 if isnewitem(d_vektor_reihe.cid_vek_y,konstant) then d_vektor_reihe.cid_vek_y.items.add(konstant);
			 d_vektor_reihe.cid_vek_x.itemindex:=getitemnr(d_vektor_reihe.cid_vek_x,konstant);
			 d_vektor_reihe.cid_vek_y.itemindex:=getitemnr(d_vektor_reihe.cid_vek_y,konstant);

	 { Faktor in EDIT-Feld schreiben: }

	 d_vektor_reihe.eid_vek_fx.text:='1';
	 d_vektor_reihe.eid_vek_fy.text:='1';
	 if e_s^.st.xbez <> '*' then    {Vorbelegung nˆtig}
	 begin
		 d_vektor_reihe.cid_vek_x.itemindex:=0;
		 d_vektor_reihe.cid_vek_y.itemindex:=0;
		 d_vektor_reihe.eid_vek_fx.text:=strr(e_s^.st.f_xb,2);
		 d_vektor_reihe.eid_vek_fy.text:=strr(e_s^.st.f_yb,2);
	 end;

		 d_vektor_reihe.cid_vek_element_anzahl.itemindex:=0;

		 setbreite(d_vektor_reihe.cid_vek_breite, liniendicke);
		 setfarbe(d_vektor_reihe.cid_vek_farbe,l_farbe);

		 setbreite(d_vektor_reihe.cid_l_SS_breite, l_SS_breite);
		 setfarbe(d_vektor_reihe.cid_l_SS_farbe, l_SS_farbe);

		 setbreite(d_vektor_reihe.cid_l_FF_breite, l_FF_breite);
		 setfarbe(d_vektor_reihe.cid_l_FF_farbe, l_FF_farbe);

		 setbreite(d_vektor_reihe.cid_res_vek_breite, res_vek_breite);
		 setfarbe(d_vektor_reihe.cid_res_vek_farbe, res_vek_farbe);

		 d_vektor_reihe.cid_l_ss.checked:=l_ss;
		 d_vektor_reihe.cid_l_ff.checked:=l_ff;
		 if polar then d_vektor_reihe.rid_vek_polar.checked:=true
		 else d_vektor_reihe.rid_vek_kartesisch.checked:=true;
		 d_vektor_reihe.cid_vek_kette.checked:=vektorkette;
		 d_vektor_reihe.cid_vek_winkel_summe.checked:=winkel_summe;
		 d_vektor_reihe.cid_res_vek.checked:=res_vek;
		 d_vektor_reihe.cid_spitze.checked:=spitze;
		 d_vektor_reihe.cid_fuss.checked:=fuss;
 if d_vektor_reihe.showmodal=mrok then
	 begin
		 eigenschaften := true;
		 e_s^.st.xbez := d_vektor_reihe.cid_vek_x.text;
		 e_s^.st.f_xb  := valr(d_vektor_reihe.eid_vek_fx.text);
		 e_s^.st.f_x := 1;
		 e_s^.st.ybez := d_vektor_reihe.cid_vek_y.text;
		 e_s^.st.f_yb  := valr(d_vektor_reihe.eid_vek_fy.text);
		 e_s^.st.f_y := 1;
		 e_s^.st.typ  := absolut;
		 e_s^.st.xskaltyp := nicht;
		 e_s^.st.yskaltyp := nicht;
		 e_s^.st.null.x := 0;
		 e_s^.st.null.y := 0;
		 liniendicke := vali(d_vektor_reihe.cid_vek_breite.text);
		 l_SS_breite := vali(d_vektor_reihe.cid_l_ss_breite.text);
		 l_FF_breite := vali(d_vektor_reihe.cid_l_ff_breite.text);
		 l_farbe := getfarbe(d_vektor_reihe.cid_vek_farbe);
		 l_SS_farbe := getfarbe(d_vektor_reihe.cid_l_ss_farbe);
		 l_FF_farbe := getfarbe(d_vektor_reihe.cid_l_ff_farbe);
		 L_SS :=d_vektor_reihe.cid_l_ss.checked;
		 L_FF := d_vektor_reihe.cid_l_ff.checked;
		 polar := d_vektor_reihe.rid_vek_polar.checked;
		 vektorkette := d_vektor_reihe.cid_vek_kette.checked;
		 winkel_summe := d_vektor_reihe.cid_vek_winkel_summe.checked;

		 res_vek := d_vektor_reihe.cid_res_vek.checked;
		 res_vek_breite := vali(d_vektor_reihe.cid_res_vek_breite.text);
		 res_vek_farbe := getfarbe(d_vektor_reihe.cid_res_vek_farbe);
		 Fuss := d_vektor_reihe.cid_fuss.checked;
		 Spitze := d_vektor_reihe.cid_spitze.checked;

		 Element_Anzahlbez:=d_vektor_reihe.cid_vek_element_anzahl.text;
		 if ((trim(Element_Anzahlbez)='0') or (trim(Element_Anzahlbez)='')) then Element_Anzahlbez:='1';
		 val(Element_Anzahlbez,wert,Code);
		 if wert<>0 then
				begin
					 Element_Anzahl_n :=round(wert);
					 if Element_Anzahl_n<1 then Element_Anzahl_n:=1;
					 if Element_Anzahl_n>250 then Element_Anzahl_n:=250;
				end
				else
					 Element_Anzahl_n :=Element_Anzahl;

{Die Anzahl der Elemente wird nur ge‰ndert,falls eine Zahl eingegeben wurde. Andernfalls, falls
ein Variablenname eingegeben wurde, soll die vorher eingestellte Anzahl erhalten bleiben.}
{     Element_Anzahl_soll:=Element_Anzahl_neu;}
{     if inhalt^.Element_Anzahl<1 then inhalt^.Element_Anzahl:=1;
		 if inhalt^.Element_Anzahl>250 then inhalt^.Element_Anzahl:=250;}
		 if (vektorkette_merk=vektorkette) then
				Element_Anzahl_aendern(Element_Anzahl_n - Element_Anzahl)
			 else
				begin
				Element_Anzahl_aendern(1-Element_Anzahl);
				Element_Anzahl_aendern(Element_Anzahl_n - 1)
				end;
	 end;
if not(vektorkette) then
	 begin
		 p0:=PElt_Item(Reihe^.at(0));
		 p0^.e_sR^.st_R.pos_:=endpos;
	 end;
Element_Anzahl_neu:=Element_Anzahl;
end;*)

procedure TVektor_Reihe.Berechne_absolut;
var
  vor_pos: Tpointreal;
  phi_sum{,xx,yy}: Real48;
  {dx,dy,}code, Elt, pz: Integer;
  P0: PElt_Item;
  procedure berechne_abs(P: PElt_Item);
  begin
    Elt := Elt + 1;
    if (Elt <= Element_Anzahl_neu){or (Elt<=Element_Anzahl_puffer)} then
    begin
      P^.Berechne_absolut_Item(e_s^.st.f_xb, e_s^.st.f_yb, e_s^.st.f_xb, e_s^.st.f_yb,
        2,e_s^.st.typ, polar,
        vor_pos, vektorkette,
        phi_sum, winkel_summe);
      vor_pos := P^.e_sR^.st_R.posr_;
      if True{winkel_summe} then 
      begin
        phi_sum := stutze_Winkel({phi_sum +} p^.e_sR^.st_R.phi);
      end;
    end;
  end;{berechne_abs}
  procedure endposfit(P: PElt_Item);
  begin
    Elt := Elt + 1;
    if (Elt <= Element_Anzahl_neu){or (Elt<=Element_Anzahl_puffer)} then
    begin
      P^.e_sR^.st_R.posr_.x := P^.e_sR^.st_R.posr_.x + P^.s_sR^.st_R.posr_.x;
			P^.e_sR^.st_R.posr_.y := P^.e_sR^.st_R.posr_.y + P^.s_sR^.st_R.posr_.y;
    end;
  end;{endposfit}
begin{berechne_absolut}
  if berechnend then exit;
  berechnend := True;
  Anzahl_bestimmen;
  endposfit_ausgefuehrt := False;
  {(s_s^.st.typ <> mitbewegen) and (s_s^.st.typ <> referenz)}
  {  IF (s_s^.st.typ = absolut) or (s_s^.st.typ = relativ) or (s_s^.st.typ = fixiert)}
{ IF (s_s^.st.typ in [absolut,relativ,fixiert]) and
    ((es_s^.st.typ in [absolut,relativ,fixiert]) or vektorkette)
  THEN}
  begin
    if s_s^.st.typ = relativ then s_s^.bild_k(startpos)
    else if s_s^.st.typ = absolut then
    begin
      if not s_s.st.null_noch_setzen and (s_s.st.ref_index <> -1) then if s_s.st.ref_index = tgedit(fparent).liste.indexof(@self) then
        begin
          if not vektorkette then es_s.bild_k(reihe_endpos);
        end
        else
        begin
          pelement(tgedit(fparent).liste.items[s_s.st.ref_index]).berechne_absolut;
          pelement(tgedit(fparent).liste.items[s_s.st.ref_index]).berechne_referenziert;
          pelement(tgedit(fparent).liste.items[s_s.st.ref_index]).berechne_mitlaufen;
          pelement(tgedit(fparent).liste.items[s_s.st.ref_index]).selbstbezug_berechnen;
				end;
      s_s^.bild_k(startpos);
    end;
    if vektorkette then fit_Elt_item1;
    if (es_s^.st.typ in [absolut, relativ]) and not (vektorkette) then
    begin
      if (es_s^.st.typ = absolut) and not es_s.st.null_noch_setzen and (es_s.st.ref_index <> -1) then if es_s.st.ref_index = tgedit(fparent).liste.indexof(@self) then s_s.bild_k(startpos)
        else
        begin
          pelement(tgedit(fparent).liste.items[es_s.st.ref_index]).berechne_absolut;
          pelement(tgedit(fparent).liste.items[es_s.st.ref_index]).berechne_referenziert;
          pelement(tgedit(fparent).liste.items[es_s.st.ref_index]).berechne_mitlaufen;
          pelement(tgedit(fparent).liste.items[es_s.st.ref_index]).selbstbezug_berechnen;
        end;
      es_s^.bild_k(reihe_endpos);
    end;
    if not (vektorkette) then
    begin
      fit_Reihe;
    end;
    Phi_sum := 0;
    Elt := 0;
    for pz := 0 to reihe^.Count - 1 do berechne_abs(pelt_item(reihe^.items[pz]));
    if (s_s^.st.typ in [absolut, relativ, fixiert]) and
      ((es_s^.st.typ in [absolut, relativ, fixiert]) or (vektorkette)) then if not (vektorkette) then
      begin
        Elt := 0;
				for pz := 0 to reihe^.Count - 1 do endposfit(pelt_item(reihe^.items[pz]));
        endposfit_ausgefuehrt := True;
      end;
    fit_endposr;
    if not (endposfit_ausgefuehrt) and not (vektorkette) then
    begin
      P0 := PElt_Item(Reihe^.at(0));
      endpos.x := round(P0^.e_sR^.st_R.posr_.x + startpos.x);
      endpos.y := round(P0^.e_sR^.st_R.posr_.y + startpos.y);
    end;
  end;

  {Damit Nachl‰ufer auch bei Polarkoordinaten richtig funktionieren}
{    pp:=PElt_Item(Reihe^.at(0));
    if s_s^.st.zeiger_auf_x <> nil then xx:=real48(s_s^.st.zeiger_auf_x^)
                            else val(s_s^.st.xbez,xx,code);
    if s_s^.st.zeiger_auf_y <> nil then yy:=real48(s_s^.st.zeiger_auf_y^)
                            else val(s_s^.st.ybez,yy,code);
    if (s_s^.st.typ=absolut) then
      begin
      xx:=s_s^.st.null.x + s_s^.st.f_xb*xx;
      yy:=s_s^.st.null.y - s_s^.st.f_yb*yy;
      end
     else
      begin
      xx:=pp^.s_sR^.st_R.pos_.x + s_s^.st.f_xb*xx;
      yy:=pp^.s_sR^.st_R.pos_.y - s_s^.st.f_yb*yy;
			end;

    fit_endposr;}{Damit Nachl‰ufer auch bei Polarkoordinaten richtig funktionieren}
  {s_s^.bild_k(startpos);}
{    Elt:=0;
    reihe^.ForEach(@berechne);}
  berechnend := False;
end;{berechne_absolut}


procedure TVektor_Reihe.Berechne_referenziert;
var 
  vor_pos: Tpointreal;
  phi_sum: Real48;
  Elt, pz: Integer;
  P0: PElt_Item;
  procedure berechne_abs(P: PElt_Item);
  begin
    Elt := Elt + 1;
    if (Elt <= Element_Anzahl_neu){or (Elt<=Element_Anzahl_puffer)} then
    begin
      P^.Berechne_absolut_Item(e_s^.st.f_xb, e_s^.st.f_yb, e_s^.st.f_xb, e_s^.st.f_yb,
        2,e_s^.st.typ, polar,
        vor_pos, vektorkette,
        phi_sum, winkel_summe);
      vor_pos := P^.e_sR^.st_R.posr_;
      if True{winkel_summe} then 
			begin
        phi_sum := stutze_Winkel({phi_sum +} p^.e_sR^.st_R.phi);
      end;
    end;
  end;{berechne_abs}
  procedure endposfit(P: PElt_Item);
  begin
    Elt := Elt + 1;
    if (Elt <= Element_Anzahl_neu) then
    begin
      P^.e_sR^.st_R.posr_.x := P^.e_sR^.st_R.posr_.x + P^.s_sR^.st_R.posr_.x;
      P^.e_sR^.st_R.posr_.y := P^.e_sR^.st_R.posr_.y + P^.s_sR^.st_R.posr_.y;
    end;
  end;
begin{berechne_referenziert}
  if berechnend then exit;
  berechnend := True;
  if (s_s^.st.typ = referenz) then
  begin
    if (s_s.st.ref_index <> -1) then if s_s.st.ref_index = tgedit(fparent).liste.indexof(@self) then
      begin
        if not vektorkette then es_s.bild_k(reihe_endpos);
      end
      else
      begin
        pelement(tgedit(fparent).liste.items[s_s.st.ref_index]).berechne_absolut;
        pelement(tgedit(fparent).liste.items[s_s.st.ref_index]).berechne_referenziert;
				pelement(tgedit(fparent).liste.items[s_s.st.ref_index]).berechne_mitlaufen;
        pelement(tgedit(fparent).liste.items[s_s.st.ref_index]).selbstbezug_berechnen;
      end;
    s_s^.bild_k(startpos);
  end;
  if vektorkette then fit_Elt_item1;

  if (es_s^.st.typ = referenz) and not (vektorkette) then
  begin
    if (es_s.st.ref_index <> -1) then if es_s.st.ref_index = tgedit(fparent).liste.indexof(@self) then s_s.bild_k(startpos)
      else
      begin
        pelement(tgedit(fparent).liste.items[es_s.st.ref_index]).berechne_absolut;
        pelement(tgedit(fparent).liste.items[es_s.st.ref_index]).berechne_referenziert;
        pelement(tgedit(fparent).liste.items[es_s.st.ref_index]).berechne_mitlaufen;
        pelement(tgedit(fparent).liste.items[es_s.st.ref_index]).selbstbezug_berechnen;
      end;
    es_s^.bild_k(reihe_endpos);
  end;
  if (s_s^.st.typ = referenz) or ((es_s^.st.typ = referenz) and not (vektorkette)) then
  begin
    if not (vektorkette) then fit_Reihe;
    phi_sum := 0;
    Elt := 0;
    for pz := 0 to reihe^.Count - 1 do berechne_abs(pelt_item(reihe^.items[pz]));
    if not (vektorkette) then
    begin
			Elt := 0;
      for pz := 0 to reihe^.Count - 1 do endposfit(pelt_item(reihe^.items[pz]));
      endposfit_ausgefuehrt := True;
    end;
  end;
  fit_endposr;{Damit Nachl‰ufer auch bei Polarkoordinaten richtig funktionieren}
  if not (endposfit_ausgefuehrt) and not (vektorkette) then
  begin
    P0 := PElt_Item(Reihe^.at(0));
    endpos.x := round(P0^.e_sR^.st_R.posr_.x + startpos.x);
    endpos.y := round(P0^.e_sR^.st_R.posr_.y + startpos.y);
  end;
  berechnend := False;
end;{berechne_referenziert}

procedure TVektor_Reihe.Berechne_mitlaufen;
var 
  vor_pos: Tpointreal;
  phi_sum: Real48;
  Elt, pz: Integer;
  procedure berechne_abs(P: PElt_Item);
  begin
    Elt := Elt + 1;
    if (Elt <= Element_Anzahl_neu){or (Elt<=Element_Anzahl_puffer)} then
    begin
      P^.Berechne_absolut_Item(e_s^.st.f_xb, e_s^.st.f_yb, e_s^.st.f_xb, e_s^.st.f_yb,
        2,e_s^.st.typ, polar,
				vor_pos, vektorkette,
        phi_sum, winkel_summe);
      vor_pos := P^.e_sR^.st_R.posr_;
      if True{winkel_summe} then 
      begin
        phi_sum := stutze_Winkel({phi_sum +} p^.e_sR^.st_R.phi);
      end;
    end;
  end;{berechne_abs}
  procedure endposfit(P: PElt_Item);
  begin
    Elt := Elt + 1;
    if (Elt <= Element_Anzahl_neu) then
    begin
      P^.e_sR^.st_R.posr_.x := P^.e_sR^.st_R.posr_.x + P^.s_sR^.st_R.posr_.x;
      P^.e_sR^.st_R.posr_.y := P^.e_sR^.st_R.posr_.y + P^.s_sR^.st_R.posr_.y;
    end;
  end;
begin{berechne_mitlaufen}
  if s_s^.st.typ = mitbewegen then
  begin
    startpos.x := reihe_endpos.x + s_s^.st.ref_dx;
    startpos.y := reihe_endpos.y + s_s^.st.ref_dy;
  end
  else if es_s^.st.typ = mitbewegen then
  begin
    reihe_endpos.x := startpos.x + es_s^.st.ref_dx;
		reihe_endpos.y := startpos.y + es_s^.st.ref_dy;
  end;

  if ((s_s^.st.typ = mitbewegen) and not (es_s^.st.typ = fixiert)) or ((es_s^.st.typ = mitbewegen) and not (s_s^.st.typ = fixiert)) then if not (vektorkette) then
    begin
      fit_Reihe;
      Phi_sum := 0;
      Elt := 0;
      for pz := 0 to reihe^.Count - 1 do berechne_abs(pelt_item(reihe^.items[pz]));
      Elt := 0;
      for pz := 0 to reihe^.Count - 1 do endposfit(pelt_item(reihe^.items[pz]));
    end;
  fit_endposr;{Damit Nachl‰ufer auch bei Polarkoordinaten richtig funktionieren}
end;{berechne_mitlaufen}

procedure TVektor_Reihe.ziehen_fit;
var 
  sdx, sdy, edx, edy, item, xl, yl, pz: Integer;
  p0, pp, p_vor: PElt_Item;
  procedure fit(P: PElt_Item);
  begin
    item := item + 1;
    if item > 0 then
    begin
      P^.s_sR^.st_R.pos_.x := P_vor^.e_sR^.st_R.pos_.x;
      P^.s_sR^.st_R.pos_.y := P_vor^.e_sR^.st_R.pos_.y;
      P^.e_sR^.st_R.pos_.x := P^.s_sR^.st_R.pos_.x + xl;
			P^.e_sR^.st_R.pos_.y := P^.s_sR^.st_R.pos_.y + yl;
    end;
    if item = Element_Anzahl - 1 then endpos := P^.e_sR^.st_R.pos_;
    p_vor := p;
  end;
  procedure fit_kette(P: PElt_Item);
  begin
    item := item + 1;
    begin
      if item > 0 then
      begin
        P^.s_sR^.st_R.pos_.x := P_vor^.e_sR^.st_R.pos_.x;
        P^.s_sR^.st_R.pos_.y := P_vor^.e_sR^.st_R.pos_.y;
      end;
      P^.e_sR^.st_R.pos_.x := round(startpos.x + xl * (item + 1) / Element_Anzahl);
      P^.e_sR^.st_R.pos_.y := round(startpos.y + yl * (item + 1) / Element_Anzahl);
    end;
    p_vor := p;
  end;
begin
  if not (vektorkette) then inherited ziehen_fit
  else
  begin
    p0 := reihe^.at(0);
    item := -1;
    if s_markiert then
    begin
			p0^.s_sR^.st_R.pos_ := startpos;
      xl := p0^.e_sR^.st_R.pos_.x - p0^.s_sR^.st_R.pos_.x;
      yl := p0^.e_sR^.st_R.pos_.y - p0^.s_sR^.st_R.pos_.y;
      p0^.s_sR^.st_R.pos_ := startpos;
{    xl:=endpos.x-startpos.x;
    yl:=endpos.y-startpos.y;}
      for pz := 0 to reihe^.Count - 1 do fit(pelt_item(reihe^.items[pz]));
    end
    else if e_markiert then
    {e_markiert=true}
    begin
      xl := endpos.x - startpos.x;
      yl := endpos.y - startpos.y;
      for pz := 0 to reihe^.Count - 1 do fit_kette(pelt_item(reihe^.items[pz]));
    end
    else
    begin
      p0^.s_sR^.st_R.pos_ := startpos;
      xl := endpos.x - startpos.x;
      yl := endpos.y - startpos.y;
      for pz := 0 to reihe^.Count - 1 do fit_kette(pelt_item(reihe^.items[pz]));
    end;
  end;{else}
end;

procedure TVektor_Reihe.Element_hinzufuegen(Anz_Elte: Byte);
var 
	i, xl, yl, item, pz: Integer;
  Pos1, Pos2: TPoint;
  p0, p_vor: PElt_Item;
  procedure fit_kette(P: PElt_Item);
  begin
    item := item + 1;
    begin
      if item > 0 then
      begin
        P^.s_sR^.st_R.pos_.x := P_vor^.e_sR^.st_R.pos_.x;
        P^.s_sR^.st_R.pos_.y := P_vor^.e_sR^.st_R.pos_.y;
      end;
      { if item<(Element_Anzahl-1) then}
      begin
        P^.e_sR^.st_R.pos_.x := round(p0^.s_sR^.st_R.pos_.x + xl * (item + 1) / Element_Anzahl);
        P^.e_sR^.st_R.pos_.y := round(p0^.s_sR^.st_R.pos_.y + yl * (item + 1) / Element_Anzahl);
      end;
    end;
    p_vor := p;
  end;
begin{TVektor_Reihe.Element_hinzuf¸gen}
  if not (vektorkette) then inherited Element_hinzufuegen(Anz_elte)
  else
  begin
    for i := 1 to Anz_Elte do {begin}
      if Element_Anzahl < 250 then
      begin
{ Die ausgeklammerten Zeilen sind machen die Vektorkette l‰nger
   P:=Reihe^.at(Element_Anzahl-1);
    pos1:=P^.e_sR^.st_R.pos_;
    pos2.x:=pos1.x + P^.e_sR^.st_R.pos_.x - P^.s_sR^.st_R.pos_.x ;
    pos2.y:=pos1.y + P^.e_sR^.st_R.pos_.y - P^.s_sR^.st_R.pos_.y ;
		Element_Anzahl:=Element_Anzahl+1;
    Reihe^.insert(new(PElt_Item, INIT(Element_Anzahl, Pos1,Pos2, l_farbe,f_farbe, markiert)));}
        {folgende Zeilen sorgen daf¸r, daﬂ die Vektorkette nicht l‰nger wird, daﬂ Verkn¸pfungen ihre Funktion behalten}
        p0 := reihe^.at(0);
        pos1 := p0^.e_sR^.st_R.pos_;
        pos2 := pos1;
        Element_Anzahl := Element_Anzahl + 1;
        Reihe^.insert(new(PElt_Item, INIT(Element_Anzahl, Pos1, Pos2, l_farbe, f_farbe, markiert)));
      end;
    begin
      item := -1;
      xl := endpos.x - startpos.x;
      yl := endpos.y - startpos.y;
      for pz := 0 to reihe^.Count - 1 do fit_kette(pelt_item(reihe^.items[pz]));
    end;
  end;
end;{TVektor_Reihe.Element_hinzuf¸gen}

procedure TVektor_Reihe.Element_loeschen(Anz_Elte: Byte);
var 
  xl, yl, item, pz: Integer;
  p0, p_vor: PElt_Item;
	procedure fit_kette(P: PElt_Item);
  begin
    item := item + 1;
    begin
      if item > 0 then
      begin
        P^.s_sR^.st_R.pos_.x := P_vor^.e_sR^.st_R.pos_.x;
        P^.s_sR^.st_R.pos_.y := P_vor^.e_sR^.st_R.pos_.y;
      end;
      { if item<(Element_Anzahl-1) then}
      begin
        P^.e_sR^.st_R.pos_.x := round(p0^.s_sR^.st_R.pos_.x + xl * (item + 1) / Element_Anzahl);
        P^.e_sR^.st_R.pos_.y := round(p0^.s_sR^.st_R.pos_.y + yl * (item + 1) / Element_Anzahl);
      end;
		end;
		p_vor := p;
	end;
begin{TVektor_Reihe.Element_loeschen}
	inherited Element_loeschen(Anz_elte);
	{Diese Alternative sorgt nur daf¸r, daﬂ bei Ver‰nderung der Element_Anzahl die GesamtVektorkettenl‰nge konstant bleibt}
	if vektorkette then
	begin
		item := -1;
		p0 := reihe^.at(0);
		xl := endpos.x - startpos.x;
		yl := endpos.y - startpos.y;
		for pz := 0 to reihe^.Count - 1 do fit_kette(pelt_item(reihe^.items[pz]));
	end;
end;{TVektor_Reihe.Element_loeschen}

procedure TVektor_Reihe.Element_Kopieren(var P: PElement);
var
	Elem: PVektor_Reihe;
	pz: Integer;
begin
	Elem := new(Pvektor_Reihe, Init(startpos, endpos, l_farbe, f_farbe, True, fparent));
	TElement.Element_Kopieren(PElement(Elem));
	Elem := PVektor_Reihe(Elem);

	Elem^.e_s^.st.typ := absolut;
	Elem^.reihe_endpos := Reihe_endpos;

	if True{es_s^.st.typ in [absolut,relativ]} then Elem^.es_s^.st := es_s^.st
	else
	begin
		Elem^.es_s^.st.typ := fixiert;
		Elem^.es_s^.st.xbez := es_s^.st.xbez;
		Elem^.es_s^.st.ybez := es_s^.st.ybez;
		Elem^.es_s^.st.f_x := es_s^.st.f_x;
		Elem^.es_s^.st.f_y := es_s^.st.f_y;
		Elem^.es_s^.st.f_xb := es_s^.st.f_xb;
		Elem^.es_s^.st.f_yb := es_s^.st.f_yb;
	end;
	elem.es_s.PhiNull := es_s.PhiNull;
	Elem.es_s.AltRefName := es_s.AltRefName;
	Elem.es_s.AltXFensterName := es_s.AltXFensterName;
	Elem.es_s.AltYFensterName := es_s.AltYFensterName;

	Elem^.vektorkette := vektorkette;
	Elem^.Leitelement := Leitelement;
	Elem^.liniendicke := liniendicke;
	Elem^.winkel_summe := winkel_summe;
	Elem^.reihe_endpos := Reihe_endpos;

	Elem^.L_SS := L_SS;
	Elem^.L_FF := L_FF;
	Elem^.L_SS_breite := L_SS_breite;
	Elem^.L_FF_breite := L_FF_breite;
	Elem^.L_SS_farbe := L_SS_farbe;
	Elem^.L_FF_farbe := L_FF_farbe;
	Elem^.res_vek := res_vek;
	Elem^.res_vek_breite := res_vek_breite;
	Elem^.res_vek_farbe := res_vek_farbe;
	Elem^.Fuss := Fuss;
	Elem^.Spitze := Spitze;

{Elem^.Element_Anzahl_aendern(1-Elem^.Element_Anzahl);
Elem^.Element_Anzahl_aendern(Element_Anzahl-1);}

	Elem^.bild_datei := bild_datei;
	elem^.horizontal_gespiegelt := horizontal_gespiegelt;
	elem^.vertikal_gespiegelt := vertikal_gespiegelt;
	elem^.alt_horizontal := alt_horizontal;
	elem^.alt_vertikal := alt_vertikal;
	elem^.xoffset := xoffset;
	elem^.yoffset := yoffset;
	if bild_datei <> '' then
	begin
		elem^.bild := tbitmap.Create;
		datei_kopieren(td + '\rv' + stri(bitmap_nr) + '.tmp', td + '\rv' + stri(rv_zaehler) + '.tmp');
		elem^.maske_erstellen;
		elem^.spiegeln(False, False);
	end;

	Elem^.Element_Anzahlbez := Element_Anzahlbez;
	for pz := 3 downto 0 do elem.Reihe^.Free(elem.Reihe^.at(pz));
	for pz := 1 to element_anzahl do
	begin
		elem^.Reihe^.insert(new(PElt_Item, INIT(pelt_Item(reihe.at(pz - 1)).elt_nr, pelt_Item(reihe.at(pz - 1)).s_sr.st_r.pos_,
			pelt_Item(reihe.at(pz - 1)).e_sr.st_r.pos_, elem^.l_farbe, elem^.f_farbe, False)));
		with pelt_item(elem^.reihe^.at(pz - 1))^ do
		begin
			s_sr^.st_r.pos_ := pelt_Item(reihe.at(pz - 1)).s_sr.st_r.pos_;
			e_sr^.st_r.pos_ := pelt_Item(reihe.at(pz - 1)).e_sr.st_r.pos_;
			typ := pelt_Item(reihe.at(pz - 1)).typ;
			s_sr^.st_r.pos_alt := s_sr^.st_r.pos_;
			e_sr^.st_r.pos_alt := e_sr^.st_r.pos_;
			s_sr^.st_r.posr_.x := s_sr^.st_r.pos_.x;
			s_sr^.st_r.posr_.y := s_sr^.st_r.pos_.y;
			e_sr^.st_r.posr_.x := e_sr^.st_r.pos_.x;
			e_sr^.st_r.posr_.y := e_sr^.st_r.pos_.y;
			s_sr^.st_r.posr_alt := s_sr^.st_r.posr_;
			e_sr^.st_r.posr_alt := e_sr^.st_r.posr_;
		end;
	end;
	elem^.element_anzahl := element_anzahl;
	elem^.element_anzahl_neu := element_anzahl;

	P := Elem;
end;

(*FUNCTION Tvektor_Reihe.Eigenschaften(Ap:tform) : boolean;
var test,DElt_Anz,Code,Element_anzahl_n :integer;
    wert:real48;
    pp:pointer;
    p0:pElt_Item;
    vektorkette_merk : boolean;
    i:integer;
    tempstring:string;
  PROCEDURE setbreite(ein:tcombobox; var breite:smallint);
    VAR tempstring : string;
		_str : array [0..entry] of char;
    c : word;
    i:integer;
    begin
		 ein.items.clear;
     for i:=1 to 10 do
       begin
			 str(i : 2,tempstring);
       ein.items.add(tempstring);
       if i=breite then ein.itemindex:=i-1;
       end;
     if (breite>10) {or (breite=0)} then
       begin
			 str(breite : 2,tempstring);
       ein.items.add(tempstring);
       ein.itemindex:=ein.items.count-1;
       end;
     end;
begin
 vektorkette_merk:=vektorkette;
 eigenschaften := false;

     d_vektor_reihe.cid_vek_x.items.clear;
     d_vektor_reihe.cid_vek_y.items.clear;
     d_vektor_reihe.cid_vek_element_anzahl.items.clear;
     if e_s^.st.xbez<>'*' then d_vektor_reihe.cid_vek_x.items.add(e_s^.st.xbez);

     if e_s^.st.ybez<>'*' then d_vektor_reihe.cid_vek_y.items.add(e_s^.st.ybez);

     if vali(element_anzahlbez)>0 then element_anzahlbez:=stri(element_anzahl);
     if Element_anzahlbez<>'*' then d_vektor_reihe.cid_vek_element_anzahl.items.add(element_anzahlbez);

   { Jetzt werden die bekannten Variablen in Combobox geschrieben : }
   for i:=1 to Variable_MaxAnzahl do
     begin
		 tempstring := VarlistFeld^.varName[i];     {&CK1:Feldname geÑndert (3x)}
     if VarlistFeld^.Dimension[i]>1 then tempstring:=VarlistFeld^.Get_IndexList_by_Varname(tempstring);{Indexstring anhÑngen}
     if tempstring <> '' then
       begin
       if isnewitem(d_vektor_reihe.cid_vek_x,tempstring) then d_vektor_reihe.cid_vek_x.items.add(tempstring);
			 if isnewitem(d_vektor_reihe.cid_vek_y,tempstring) then d_vektor_reihe.cid_vek_y.items.add(tempstring);
       if isnewitem(d_vektor_reihe.cid_vek_element_anzahl,tempstring) then d_vektor_reihe.cid_vek_element_anzahl.items.add(tempstring);
       end;
     end;
       if isnewitem(d_vektor_reihe.cid_vek_x,konstant) then d_vektor_reihe.cid_vek_x.items.add(konstant);
       if isnewitem(d_vektor_reihe.cid_vek_y,konstant) then d_vektor_reihe.cid_vek_y.items.add(konstant);
			 d_vektor_reihe.cid_vek_x.itemindex:=getitemnr(d_vektor_reihe.cid_vek_x,konstant);
       d_vektor_reihe.cid_vek_y.itemindex:=getitemnr(d_vektor_reihe.cid_vek_y,konstant);

   { Faktor in EDIT-Feld schreiben: }

   d_vektor_reihe.eid_vek_fx.text:='1';
   d_vektor_reihe.eid_vek_fy.text:='1';
   if e_s^.st.xbez <> '*' then    {Vorbelegung nˆtig}
   begin
     d_vektor_reihe.cid_vek_x.itemindex:=0;
     d_vektor_reihe.cid_vek_y.itemindex:=0;
     d_vektor_reihe.eid_vek_fx.text:=strr(e_s^.st.f_xb,2);
		 d_vektor_reihe.eid_vek_fy.text:=strr(e_s^.st.f_yb,2);
   end;

     d_vektor_reihe.cid_vek_element_anzahl.itemindex:=0;

		 setbreite(d_vektor_reihe.cid_vek_breite, liniendicke);
     setfarbe(d_vektor_reihe.cid_vek_farbe,l_farbe);

     setbreite(d_vektor_reihe.cid_l_SS_breite, l_SS_breite);
		 setfarbe(d_vektor_reihe.cid_l_SS_farbe, l_SS_farbe);

     setbreite(d_vektor_reihe.cid_l_FF_breite, l_FF_breite);
     setfarbe(d_vektor_reihe.cid_l_FF_farbe, l_FF_farbe);

     setbreite(d_vektor_reihe.cid_res_vek_breite, res_vek_breite);
     setfarbe(d_vektor_reihe.cid_res_vek_farbe, res_vek_farbe);

     d_vektor_reihe.cid_l_ss.checked:=l_ss;
     d_vektor_reihe.cid_l_ff.checked:=l_ff;
     if polar then d_vektor_reihe.rid_vek_polar.checked:=true
     else d_vektor_reihe.rid_vek_kartesisch.checked:=true;
     d_vektor_reihe.cid_vek_kette.checked:=vektorkette;
     d_vektor_reihe.cid_vek_winkel_summe.checked:=winkel_summe;
     d_vektor_reihe.cid_res_vek.checked:=res_vek;
     d_vektor_reihe.cid_spitze.checked:=spitze;
     d_vektor_reihe.cid_fuss.checked:=fuss;
 if d_vektor_reihe.showmodal=mrok then
	 begin
     eigenschaften := true;
     e_s^.st.xbez := d_vektor_reihe.cid_vek_x.text;
     e_s^.st.f_xb  := valr(d_vektor_reihe.eid_vek_fx.text);
     e_s^.st.f_x := 1;
     e_s^.st.ybez := d_vektor_reihe.cid_vek_y.text;
		 e_s^.st.f_yb  := valr(d_vektor_reihe.eid_vek_fy.text);
     e_s^.st.f_y := 1;
     e_s^.st.typ  := absolut;
		 e_s^.st.xskaltyp := nicht;
     e_s^.st.yskaltyp := nicht;
     e_s^.st.null.x := 0;
     e_s^.st.null.y := 0;
     liniendicke := vali(d_vektor_reihe.cid_vek_breite.text);
     l_SS_breite := vali(d_vektor_reihe.cid_l_ss_breite.text);
     l_FF_breite := vali(d_vektor_reihe.cid_l_ff_breite.text);
     l_farbe := getfarbe(d_vektor_reihe.cid_vek_farbe);
		 l_SS_farbe := getfarbe(d_vektor_reihe.cid_l_ss_farbe);
     l_FF_farbe := getfarbe(d_vektor_reihe.cid_l_ff_farbe);
     L_SS :=d_vektor_reihe.cid_l_ss.checked;
     L_FF := d_vektor_reihe.cid_l_ff.checked;
     polar := d_vektor_reihe.rid_vek_polar.checked;
     vektorkette := d_vektor_reihe.cid_vek_kette.checked;
     winkel_summe := d_vektor_reihe.cid_vek_winkel_summe.checked;

     res_vek := d_vektor_reihe.cid_res_vek.checked;
     res_vek_breite := vali(d_vektor_reihe.cid_res_vek_breite.text);
		 res_vek_farbe := getfarbe(d_vektor_reihe.cid_res_vek_farbe);
     Fuss := d_vektor_reihe.cid_fuss.checked;
     Spitze := d_vektor_reihe.cid_spitze.checked;

     Element_Anzahlbez:=d_vektor_reihe.cid_vek_element_anzahl.text;
     if ((trim(Element_Anzahlbez)='0') or (trim(Element_Anzahlbez)='')) then Element_Anzahlbez:='1';
     val(Element_Anzahlbez,wert,Code);
		 if wert<>0 then
        begin
					 Element_Anzahl_n :=round(wert);
           if Element_Anzahl_n<1 then Element_Anzahl_n:=1;
           if Element_Anzahl_n>250 then Element_Anzahl_n:=250;
        end
        else
           Element_Anzahl_n :=Element_Anzahl;

{Die Anzahl der Elemente wird nur ge‰ndert,falls eine Zahl eingegeben wurde. Andernfalls, falls
ein Variablenname eingegeben wurde, soll die vorher eingestellte Anzahl erhalten bleiben.}
{     Element_Anzahl_soll:=Element_Anzahl_neu;}
{     if inhalt^.Element_Anzahl<1 then inhalt^.Element_Anzahl:=1;
     if inhalt^.Element_Anzahl>250 then inhalt^.Element_Anzahl:=250;}
     if (vektorkette_merk=vektorkette) then
        Element_Anzahl_aendern(Element_Anzahl_n - Element_Anzahl)
       else
        begin
        Element_Anzahl_aendern(1-Element_Anzahl);
        Element_Anzahl_aendern(Element_Anzahl_n - 1)
				end;
   end;
if not(vektorkette) then
   begin
     p0:=PElt_Item(Reihe^.at(0));
     p0^.e_sR^.st_R.pos_:=endpos;
   end;
Element_Anzahl_neu:=Element_Anzahl;
end;*)

{%PK2 Ende}

procedure Tvektor_reihe.Zeichne_Verbindung(DC: HDC; liste: pcollectionx);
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
  if es_s^.st.typ = referenz then
  begin
    x1 := reihe_endpos.x;
    y1 := reihe_endpos.y;
    bezug := pelement(liste^.items^[es_s^.st.ref_index]);
    bezug^.get_bezugpos(bezugpos, es_s^.st.ref_punkt);
    x2 := bezugpos.x;
    y2 := bezugpos.y;
    Moveto(DC, x1, y1);
    lineto(DC, x2, y2);
  end;
end;

procedure Tvektor_reihe.zeichne_nullpunkt(dc: hdc; welche_zeichnen: tnullpunkt_markierte);
var 
  stift, altstift: Hpen;
begin
  if not (tgedit(fparent).werkzeug in [ed_ziehen..ed_ziehen_alu, ed_verschieben]) then if pakmaform.global_zwischenspeichern then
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
      if ((welche_zeichnen = markierte) and es_markiert) or (welche_zeichnen in [alle, nur_e]) then if (es_s^.st.typ = absolut) and not es_s^.st.null_noch_setzen then
        begin
          if es_s.st.ref_index = -1 then
          begin
            tgedit(fparent).animations_canvas.pen.color := clblue;
          end
          else tgedit(fparent).animations_canvas.pen.color := cllime;
          tgedit(fparent).animations_canvas.moveTo(reihe_endpos.x, reihe_endpos.y);
          tgedit(fparent).animations_canvas.lineTo(es_s^.st.null.x, es_s^.st.null.y);
          if es_s.st.ref_index = -1 then tgedit(fparent).animations_canvas.draw(es_s^.st.null.x - 2,es_s^.st.null.y - 2,abs_nullpunkt_bmp)
          else tgedit(fparent).animations_canvas.draw(es_s^.st.null.x - 2,es_s^.st.null.y - 2,rel_nullpunkt_bmp);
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
      if ((welche_zeichnen = markierte) and es_markiert) or (welche_zeichnen in [alle, nur_e]) then if (es_s^.st.typ = absolut) and not es_s^.st.null_noch_setzen then
        begin
          if es_s.st.ref_index = -1 then
          begin
            stift := createpen(ps_dot, 1,rgb(0,0,255));
						altstift := selectobject(DC, stift);
          end
          else
          begin
            stift := createpen(ps_dot, 1,rgb(0,255,0));
            altstift := selectobject(DC, stift);
          end;
          moveTo(dc, reihe_endpos.x, reihe_endpos.y);
          lineTo(dc, es_s^.st.null.x, es_s^.st.null.y);
          if es_s.st.ref_index = -1 then zeichne_bitmap_transparent(dc, es_s^.st.null.x - 2,es_s^.st.null.y - 2,abs_nullpunkt_bmp, clwhite)
          else zeichne_bitmap_transparent(dc, es_s^.st.null.x - 2,es_s^.st.null.y - 2,
              rel_nullpunkt_bmp, clwhite);
          selectobject(DC, altstift);
          deleteobject(stift);
        end;
    end;
end;

procedure tvektor_reihe.zeichne_nachlaeufer(dc: hdc);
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
      if es_markiert and (es_s.st.typ = referenz) then
      begin
        tgedit(fparent).animations_canvas.moveTo(reihe_endpos.x, reihe_endpos.y);
        case es_s.st.ref_punkt of
          startp: tgedit(fparent).animations_canvas.lineTo(pelement(tgedit(fparent).liste.items[es_s^.st.ref_index]).startpos.x, pelement(tgedit(fparent).liste.items[es_s^.st.ref_index]).startpos.y);
          endp: tgedit(fparent).animations_canvas.lineTo(pelement(tgedit(fparent).liste.items[es_s^.st.ref_index]).endpos.x, pelement(tgedit(fparent).liste.items[es_s^.st.ref_index]).endpos.y);
          reihe_endp: tgedit(fparent).animations_canvas.lineTo(pvektor_reihe(tgedit(fparent).liste.items[es_s^.st.ref_index]).reihe_endpos.x,
              pvektor_reihe(tgedit(fparent).liste.items[es_s^.st.ref_index]).reihe_endpos.y);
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
      if es_markiert and (es_s.st.typ = referenz) then
      begin
        moveTo(dc, reihe_endpos.x, reihe_endpos.y);
        case es_s.st.ref_punkt of
          startp: lineTo(dc, pelement(tgedit(fparent).liste.items[es_s^.st.ref_index]).startpos.x, pelement(tgedit(fparent).liste.items[es_s^.st.ref_index]).startpos.y);
          endp: lineTo(dc, pelement(tgedit(fparent).liste.items[es_s^.st.ref_index]).endpos.x, pelement(tgedit(fparent).liste.items[es_s^.st.ref_index]).endpos.y);
          reihe_endp: lineTo(dc, pvektor_reihe(tgedit(fparent).liste.items[es_s^.st.ref_index]).reihe_endpos.x, pvektor_reihe(tgedit(fparent).liste.items[es_s^.st.ref_index]).reihe_endpos.y);
        end;
      end;
      selectobject(DC, altstift);
      deleteobject(stift);
    end;
end;

procedure Tvektor_reihe.setze_relativen_nullpunkt(bezug_index: Integer; bezug_punkt: TVerb_punkt);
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
  else if es_markiert then
  begin
    es_s^.st.null_noch_setzen := False;
    es_s^.st.ref_index := bezug_index;
    es_s^.st.ref_punkt := bezug_punkt;
    if pelement(tgedit(fparent).liste.items[bezug_index]).typ = ed_graph then
    begin
      es_s.st.null := l2s(pgrafenfenster(tgedit(fparent).liste.items[bezug_index]).graf_data[maximum(1,minimum(max, Integer(bezug_punkt)))].ursprung);
    end
    else case bezug_punkt of
        startp: es_s^.st.null := l2s(pelement(tgedit(fparent).liste.items[bezug_index]).startpos);
        endp: es_s^.st.null := l2s(pelement(tgedit(fparent).liste.items[bezug_index]).endpos);
        reihe_endp: es_s^.st.null := l2s(pvektor_reihe(tgedit(fparent).liste.items[bezug_index]).reihe_endpos);
      end;
  end;
  setze_referenz(tgedit(fparent).liste);
end;

procedure tvektor_reihe.aktualisiere_elemente;
var 
  pz: Longint;
begin
	for pz := 0 to reihe^.Count - 1 do with pelt_item(reihe^.at(pz))^ do
		begin
			s_sR^.st_R.posr_.x := s_sR^.st_R.pos_.x;
			s_sR^.st_R.posr_.y := s_sR^.st_R.pos_.y;
			e_sR^.st_R.posr_.x := e_sR^.st_R.pos_.x;
			e_sR^.st_R.posr_.y := e_sR^.st_R.pos_.y;
		end;
end;

procedure tvektor_reihe.verschiebe_abs_versatz;
begin
	if (s_s.st.typ = absolut) then
	begin
		if (s_s.st.xbez = konst) and ((s_s.st.xskal = '*') or (s_s.st.xskal = konstant)) then s_s.st.f_X := Startpos.x - s_s.st.Null.x;
		if (s_s.st.ybez = konst) and ((s_s.st.yskal = '*') or (s_s.st.yskal = konstant)) then s_s.st.f_y := Startpos.Y - s_s.st.Null.Y;
	end;
	if (es_s.st.typ = absolut) then
	begin
		if (es_s.st.xbez = konst) and ((es_s.st.xskal = '*') or (es_s.st.xskal = konstant)) then es_s.st.f_X := reihe_Endpos.x - es_s.st.Null.x;
		if (es_s.st.ybez = konst) and ((es_s.st.yskal = '*') or (es_s.st.yskal = konstant)) then es_s.st.f_y := reihe_Endpos.Y - es_s.st.Null.Y;
	end;
end;

end.

type
	PMyCheckbox = ^TCheckbox;
  TMyCheckbox = object(TCheckbox)
    procedure setcheck(CheckFlag: Word); virtual;
    procedure BNClicked(var Msg: TMessage); virtual nf_First + bn_Clicked;
		procedure WMLButtondown(var Msg: TMessage); virtual wm_First + wm_LButtonDown;
  end;

  Pvektor_Reihe_diag = ^Tvektor_Reihe_diag;
  Tvektor_Reihe_diag = object(TDialog)
    ein_xbez,
    ein_ybez,
    ein_liniendicke,
    ein_l_farbe,
    ein_Element_Anzahlbez: PCombobox;
    ein_xf,
    ein_yf: PEdit;
    eingabe: PEigenschaften_Reihe;
    {zus‰tzlich f¸r Reihenelemente}
    {ein_Element_Anzahl    :PEdit;}
    ein_L_SS_breite,
    ein_L_FF_breite,
    ein_res_vek_breite, {:PListbox;}
    ein_L_SS_farbe,
    ein_L_FF_farbe,
    ein_res_vek_farbe: PCombobox;
    ein_L_SS,
    ein_L_FF: PMyCheckbox;
    ein_polar,
    ein_vektorkette,
    ein_winkel_summe,
    ein_res_vek,
    ein_Fuss,
    ein_Spitze: PCheckbox;
    constructor Init(AParent: PWindowsObject; AName: PChar; OutPut: PEigenschaften_Reihe);
    destructor done; virtual;{&SB29: neu}
    procedure Setupwindow; virtual;
    procedure OK(var Msg: TMEssage); virtual id_first + id_ok;
    procedure CANCEL(var Msg: TMEssage); virtual id_first + id_cancel;
  end;

  { $ I pk5.inc} {Code f¸r Dialoge der Reihenelemente}
  {jetzt direkt eingebunden}



  {*************************}
  {*  TMyCheckbox          *}
  {*************************}

procedure TMyCheckbox.setcheck(CheckFlag: Word);
begin
  inherited setcheck(CheckFlag);
  writeln('Ok Setcheck')
end;

procedure TMyCheckbox.BNClicked(var Msg: TMessage);
begin
  inherited BNClicked(Msg);
  writeln('Ok BNClicked')
end;

procedure TMyCheckbox.WMLButtondown(var Msg: TMessage);
begin
  writeln('OK WMLButtondown');
  inherited WMLButtondown(Msg);
end;

{ *********************** }
{ *  TVektor_Reihe_diag * }
{ *********************** }

constructor TVektor_Reihe_diag.Init(AParent: PWindowsObject; AName: PChar; OutPut: PEigenschaften_Reihe);
begin
  TDialog.Init(Aparent, Aname);
  eingabe := Output;
  ein_xbez := New(PCombobox, Initresource(@self, id_vek_x, entry));
  ein_ybez := New(PCombobox, Initresource(@self, id_vek_y, entry));
  ein_xf := New(PEdit, Initresource(@self, id_vek_fx, entry));
  ein_yf := New(PEdit, Initresource(@self, id_vek_fy, entry));
  {   ein_Element_Anzahl:= New(PEdit,Initresource(@self,id_vek_Element_Anzahl,5));}
  ein_Element_Anzahlbez := New(PCombobox, Initresource(@self, id_vek_Element_Anzahl, entry));
  ein_liniendicke := New(PCombobox, Initresource(@self, id_vek_breite, entry));
  ein_l_farbe := New(PCombobox, Initresource(@self, id_vek_farbe, entry));
  {  ein_Leitelement:= New(PEdit,Initresource(@self,id_vek_Leitelement,3));}
  { diese Zeile ist nicht mehr nˆtig:  ein_IndexAngabe:= New(PEdit,Initresource(@self,id_vek_IndexAngabe,3));}
  {vor¸bergehend deaktiviert, damit ich es eher zu laufen bringe}
  ein_L_SS := New(PMyCheckbox, InitResource(@self, id_L_SS));
  ein_L_FF := New(PMyCheckbox, InitResource(@self, id_L_FF));
  ein_L_SS_breite := New(PComboBox, Initresource(@self, id_L_SS_breite, entry));
  ein_L_SS_Farbe := New(PCombobox, Initresource(@self, id_L_SS_Farbe, entry));
  ein_L_FF_breite := New(PComboBox, Initresource(@self, id_L_FF_breite, entry));
  ein_L_FF_Farbe := New(PCombobox, Initresource(@self, id_L_FF_Farbe, entry));
  ein_res_vek_breite := New(PComboBox, Initresource(@self, id_res_vek_breite, entry));
  ein_res_vek_Farbe := New(PCombobox, Initresource(@self, id_res_vek_Farbe, entry));
  {  ein_polar       := New(PCheckbox,InitResource(@self,id_vek_polar));}
  ein_vektorkette := New(PCheckbox, InitResource(@self, id_vek_kette));
  ein_winkel_summe := New(PCheckbox, InitResource(@self, id_vek_winkel_summe));
  ein_res_vek := New(PCheckbox, InitResource(@self, id_res_vek));
  ein_Fuss := New(PCheckbox, InitResource(@self, id_Fuss));
  ein_Spitze := New(PCheckbox, InitResource(@self, id_Spitze));
end;

destructor tvektor_reihe_diag.done;{&SB29: neu}
begin
  dispose(ein_xbez, done);
  dispose(ein_ybez, done);
  dispose(ein_xf, done);
  dispose(ein_yf, done);
  dispose(ein_element_anzahlbez, done);
  dispose(ein_liniendicke, done);
  dispose(ein_l_farbe, done);
  dispose(ein_l_ss, done);
  dispose(ein_l_ff, done);
  dispose(ein_l_ss_breite, done);
  dispose(ein_l_ss_farbe, done);
  dispose(ein_l_ff_breite, done);
  dispose(ein_l_ff_farbe, done);
  dispose(ein_res_vek_breite, done);
  dispose(ein_res_vek_farbe, done);
  dispose(ein_vektorkette, done);
  dispose(ein_winkel_summe, done);
  dispose(ein_res_vek, done);
  dispose(ein_fuss, done);
  dispose(ein_spitze, done);
  tdialog.done;
end;

procedure TVektor_Reihe_diag.Setupwindow;
var 
  tempstring: String;
  _str: array[0..entry] of Char;
  c: Word;
  i: Integer;
  procedure setfarbe(ein: PListbox; var farbe: TcoloR);
  begin
    ein^.addstring({$ifdef usa}'black'{$else}'schwarz'{$endif});
    ein^.addstring({$ifdef usa}'white'{$else}'weiﬂ'{$endif});
    ein^.addstring({$ifdef usa}'blue'{$else}'blau'{$endif});
    ein^.addstring({$ifdef usa}'red'{$else}'rot'{$endif});
    ein^.addstring({$ifdef usa}'green'{$else}'gr¸n'{$endif});
    ein^.addstring({$ifdef usa}'yellow'{$else}'gelb'{$endif});
    ein^.addstring({$ifdef usa}'turquoise'{$else}'t¸rkis'{$endif});
    ein^.addstring({$ifdef usa}'violet'{$else}'violett'{$endif});

    if farbe = f_schwarz then ein^.setselstring({$ifdef usa}'black'{$else}'schwarz'{$endif}, - 1);
    if farbe = f_weiss then ein^.setselstring({$ifdef usa}'white'{$else}'weiﬂ'{$endif}, - 1);
    if farbe = f_blau then ein^.setselstring({$ifdef usa}'blue'{$else}'blau'{$endif}, - 1);
    if farbe = f_rot then ein^.setselstring({$ifdef usa}'red'{$else}'rot'{$endif}, - 1);
    if farbe = f_gruen then ein^.setselstring({$ifdef usa}'green'{$else}'gr¸n'{$endif}, - 1);
    if farbe = f_gelb then ein^.setselstring({$ifdef usa}'yellow'{$else}'gelb'{$endif}, - 1);
    if farbe = f_tuerkis then ein^.setselstring({$ifdef usa}'turquoise'{$else}'t¸rkis'{$endif}, - 1);
    if farbe = f_violett then ein^.setselstring({$ifdef usa}'violet'{$else}'violett'{$endif}, - 1);
  end;
  procedure setbreite(ein: PListbox; var breite: Smallint);
  var 
    tempstring: String;
    _str: array[0..entry] of Char;
    c: Word;
    i: Integer;
  begin
    for i := 1 to 10 do
    begin
      str(i: 2,tempstring);
      strpcopy(_str, tempstring);
      ein^.addstring(_str);
      if i = breite then ein^.setselstring(_str, 0);
    end;
    if (breite > 10){or (breite=0)} then
    begin
      str(breite: 2,tempstring);
      strpcopy(_str, tempstring);
      ein^.addstring(_str);
      ein^.setselstring(_str, 0);
    end;
  end;
begin
  TDialog.setupwindow;
  if eingabe^.xbez <> '*' then 
  begin
    strpcopy(_str, eingabe^.xbez);
    ein_xbez^.addstring(_str);
  end;

  if eingabe^.ybez <> '*' then 
  begin
    strpcopy(_str, eingabe^.ybez);
    ein_ybez^.addstring(_str);
  end;

  if eingabe^.Element_anzahlbez <> '*' then 
  begin
    strpcopy(_str, eingabe^.Element_anzahlbez);
    ein_Element_Anzahlbez^.addstring(_str);
  end;

  { Jetzt werden die bekannten Variablen in Combobox geschrieben : }
  for i := 1 to Variable_MaxAnzahl do
  begin
    tempstring := VarlistFeld^.varName[i];{&CK1:Feldname geÑndert (3x)}
    if VarlistFeld^.Dimension[i] > 1 then tempstring := VarlistFeld^.Get_IndexList_by_Varname(tempstring);{Indexstring anhÑngen}
    if tempstring <> '' then
    begin
      StrPCopy(_str, tempstring);
      ein_xbez^.addstring(_str);
      ein_ybez^.addstring(_str);
      ein_Element_Anzahlbez^.addstring(_str);
    end;
  end;
(*   ein_xbez^.addstring({$ifdef usa}'[ constant ]=1'{$else}'[ konstant ]=1'{$endif});
   ein_ybez^.addstring({$ifdef usa}'[ constant ]=1'{$else}'[ konstant ]=1'{$endif});
   ein_ybez^.setselstring({$ifdef usa}'[ constant ]=1'{$else}'[ konstant ]=1'{$endif},-1);
   ein_xbez^.setselstring({$ifdef usa}'[ constant ]=1'{$else}'[ konstant ]=1'{$endif},-1);*)
  ein_xbez^.addstring(konstant);
  ein_ybez^.addstring(konstant);
  ein_ybez^.setselstring(konstant, - 1);
  ein_xbez^.setselstring(konstant, - 1);


  { Faktor in EDIT-Feld schreiben: }

  ein_xf^.settext('1');
  ein_yf^.settext('1');
  if eingabe^.xbez <> '*' then
  {Vorbelegung nˆtig}
  begin
    strpcopy(_str, eingabe^.xbez);
    ein_xbez^.setselstring(_str, - 1);

    strpcopy(_str, eingabe^.ybez);
    ein_ybez^.setselstring(_str, - 1);

    str(eingabe^.xfaktor: 5: 2,tempstring);
    strpcopy(_str, tempstring);
    ein_xf^.settext(_str);

    str(eingabe^.yfaktor: 5: 2,tempstring);
    strpcopy(_str, tempstring);
    ein_yf^.settext(_str);
  end;

  if eingabe^.xbez = '*' then 
  begin
    ein_xbez^.setselstring(konstant, 0);
    {if eingabe^.ybez = '*' then}
    ein_ybez^.setselstring(konstant, 0);
(*   {if eingabe^.xfaktor = 0 then} ein_xbez^.setselstring
         (konstant{$ifdef usa}'[ constant ]=1'{$else}'[ konstant ]=1'{$endif},0);
   {if eingabe^.yfaktor = 0 then} ein_ybez^.setselstring({$ifdef usa}'[ constant ]=1'{$else}'[ konstant ]=1'{$endif},0);*)
  end;

  {zus‰tzliche Steuerelemente f¸r ReihenVektor}
{   str(eingabe^.Leitelement : 3,tempstring);
   strpcopy(_str,tempstring);
   ein_Leitelement^.settext(_str);}

{   str(eingabe^.Element_Anzahl : 5,tempstring);
   strpcopy(_str,trim(tempstring));
   ein_Element_Anzahl^.settext(_str); }

  strpcopy(_str, eingabe^.Element_Anzahlbez);
  ein_Element_Anzahlbez^.setselstring(_str, - 1);

  setbreite(ein_liniendicke, eingabe^.liniendicke);
  setfarbe(ein_l_farbe, eingabe^.l_farbe);

  setbreite(ein_l_SS_breite, eingabe^.l_SS_breite);
  setfarbe(ein_l_SS_farbe, eingabe^.l_SS_farbe);

  setbreite(ein_l_FF_breite, eingabe^.l_FF_breite);
  setfarbe(ein_l_FF_farbe, eingabe^.l_FF_farbe);

  setbreite(ein_res_vek_breite, eingabe^.res_vek_breite);
  setfarbe(ein_res_vek_farbe, eingabe^.res_vek_farbe);

  if eingabe^.L_SS = 1 then ein_L_SS^.check 
  else ein_L_SS^.uncheck;
  if eingabe^.L_FF = 1 then ein_L_FF^.check 
  else ein_L_FF^.uncheck;

{     if eingabe^.polar=1 then ein_polar^.check else ein_polar^.uncheck;
soll jetzt mit Radiobuttons gelˆst werden:}
  if eingabe^.polar = 1 then
  begin
    senddlgitemmessage(handle, id_vek_polar, bm_setcheck, 1,0);
    senddlgitemmessage(handle, id_vek_kartesisch, bm_setcheck, 0,0);
  end
  else
  begin
    senddlgitemmessage(handle, id_vek_polar, bm_setcheck, 0,0);
    senddlgitemmessage(handle, id_vek_kartesisch, bm_setcheck, 1,0);
  end;



  if eingabe^.vektorkette = 1 then ein_vektorkette^.check 
  else ein_vektorkette^.uncheck;
  if eingabe^.winkel_summe = 1 then ein_winkel_summe^.check 
  else ein_winkel_summe^.uncheck;
  if eingabe^.res_vek = 1 then ein_res_vek^.check 
  else ein_res_vek^.uncheck;
  if eingabe^.Fuss = 1 then ein_Fuss^.check 
  else ein_Fuss^.uncheck;
  if eingabe^.Spitze = 1 then ein_Spitze^.check 
  else ein_Spitze^.uncheck;
end;

procedure TVektor_Reihe_diag.OK(var Msg: TMessage);
var 
  _str: array[0..entry] of Char;
  tempstring: String;
  err: Integer;
  procedure getfarbe(ein: PListbox; var farbe: TcoloR);
  var 
    _str: array[0..entry] of Char;
    tempstring: String;
  begin
    ein^.getselstring(_str, entry);
    tempstring := strpas(_str);
    if tempstring = {$ifdef usa}'black'{$else}'schwarz'{$endif} then farbe := f_schwarz;
    if tempstring = {$ifdef usa}'white'{$else}'weiﬂ'{$endif} then farbe := f_weiss;
    if tempstring = {$ifdef usa}'blue'{$else}'blau'{$endif} then farbe := f_blau;
    if tempstring = {$ifdef usa}'red'{$else}'rot'{$endif} then farbe := f_rot;
    if tempstring = {$ifdef usa}'green'{$else}'gr¸n'{$endif} then farbe := f_gruen;
    if tempstring = {$ifdef usa}'yellow'{$else}'gelb'{$endif} then farbe := f_gelb;
    if tempstring = {$ifdef usa}'turquoise'{$else}'t¸rkis'{$endif} then farbe := f_tuerkis;
    if tempstring = {$ifdef usa}'violet'{$else}'violett'{$endif} then farbe := f_violett;
  end;
begin
  TDialog.OK(msg);

  ein_xbez^.gettext(_str, entry);{PK2: getselection in gettext ge‰ndert um Texteingabe zu ermˆglichen}
  eingabe^.xbez := strpas(_str);

  ein_ybez^.gettext(_str, entry);
  eingabe^.ybez := strpas(_str);

  ein_xf^.gettext(_str, entry);
  tempstring := strpas(_str);
  val(tempstring, eingabe^.xfaktor, err);

  ein_yf^.gettext(_str, entry);
  tempstring := strpas(_str);
  val(tempstring, eingabe^.yfaktor, err);

  (* if eingabe^.xbez ={$ifdef usa}'[ constant ]'{$else}'[ konstant ]'{$endif}*)
{ if eingabe^.xbez = konstant
     then
     begin
      ein_xbez^.getstring(_str,0);
      eingabe^.xbez := strpas(_str);
      eingabe^.xfaktor := 0;
     end;

 if eingabe^.ybez = konstant
     then
     begin
      ein_ybez^.getstring(_str,0);
      eingabe^.ybez := strpas(_str);
      eingabe^.yfaktor := 0;
     end;}

  { ein_Element_Anzahl^.gettext(_str,entry);}
  ein_Element_Anzahlbez^.gettext(_str, entry);
  eingabe^.Element_Anzahlbez := strpas(_str);

  tempstring := strpas(_str);
  val(tempstring, eingabe^.Element_Anzahl, err);

  ein_liniendicke^.gettext(_str, entry);
  tempstring := strpas(_str);
  val(tempstring, eingabe^.liniendicke, err);
  getfarbe(ein_l_farbe, eingabe^.l_farbe);

  ein_l_SS_breite^.gettext(_str, entry);
  tempstring := strpas(_str);
  val(tempstring, eingabe^.l_SS_breite, err);
  getfarbe(ein_l_SS_farbe, eingabe^.l_SS_farbe);

  ein_l_FF_breite^.gettext(_str, entry);
  tempstring := strpas(_str);
  val(tempstring, eingabe^.l_FF_breite, err);
  getfarbe(ein_l_FF_farbe, eingabe^.l_FF_farbe);

  ein_res_vek_breite^.gettext(_str, entry);
  tempstring := strpas(_str);
  val(tempstring, eingabe^.res_vek_breite, err);
  getfarbe(ein_res_vek_farbe, eingabe^.res_vek_farbe);

  eingabe^.L_SS := ein_L_SS^.getcheck;
  eingabe^.L_FF := ein_L_FF^.getcheck;

  { eingabe^.polar := ein_polar^.getcheck; }
  eingabe^.polar := senddlgitemmessage(handle, id_vek_polar, bm_getcheck, 0,0);{ <> 0}
{  then eingabe^.polar:=0;
  else eingabe^.polar:=1;}

  eingabe^.vektorkette := ein_vektorkette^.getcheck;
  eingabe^.winkel_summe := ein_winkel_summe^.getcheck;
  eingabe^.res_vek := ein_res_vek^.getcheck;
  eingabe^.Fuss := ein_Fuss^.getcheck;
  eingabe^.Spitze := ein_Spitze^.getcheck;
end;

procedure TVektor_Reihe_diag.CANCEL(var Msg: TMessage);
begin
  TDialog.CANCEL(msg);
end;

constructor TElt_Item.Load(var S: TStream);
begin
  S.Read(Elt_Nr, SizeOf(Elt_Nr));
  S.Read(markiert, SizeOf(markiert));
  S.Read(s_markiert, SizeOf(s_markiert));
  S.Read(e_markiert, SizeOf(e_markiert));
  S.Read(typ, SizeOf(typ));
{s_sR^.load(S);
e_sR^.load(S);}
  s_sR := PPosition_Reihe(S.Get);
  e_sR := PPosition_Reihe(S.Get);
end;

procedure TElt_Item.Store(var S: TStream);
begin
  S.Write(Elt_Nr, SizeOf(Elt_Nr));
  S.Write(markiert, SizeOf(markiert));
  S.Write(s_markiert, SizeOf(s_markiert));
  S.Write(e_markiert, SizeOf(e_markiert));
  S.Write(typ, SizeOf(typ));
{s_sR^.store(S);
e_sR^.store(S);}
  S.Put(s_sR);
  S.Put(e_sR);
end;

const
  {Registerungs-Rekord f¸r Stream zur Speicherung der Kollektion:}
  RElt_Item: TStreamRec = (ObjType: 1017;
    VmtLink: Ofs(TypeOF(TElt_Item) ^);
    load: @TElt_Item.load;
    store: @TElt_Item.store);
  RPosition_Reihe: TStreamRec = (ObjType: 1016;
    VmtLink: Ofs(TypeOF(TPosition_Reihe) ^);
    load: @TPosition_Reihe.load;
    store: @TPosition_Reihe.store);
{RElement_Reihe : TStreamRec=( ObjType : 1014;
                        VmtLink : Ofs(TypeOF(TElement_Reihe)^);
                        load    : @TElement_Reihe.load;
                        store   : @TElement_Reihe.store);}
{%PK Dies ist der Kriminelle Versuch bei altem Pakmaformat den TVektorN als TVektor
     lesen zu kˆnnen}
  RElement_Reihe: TStreamRec = (ObjType: 1014;
    VmtLink: Ofs(TypeOF(TVektor) ^);
    load: @TVektor.load;
    store: @TVektor.store);
  RVektor_Reihe: TStreamRec = (ObjType: 1015;
    VmtLink: Ofs(TypeOF(TVektor_Reihe) ^);
    load: @TVektor_Reihe.load;
    store: @TVektor_Reihe.store);

constructor TPosition_Reihe.Load(var S: TStream);
begin
  with st_R do
  begin
    new(Zeiger_auf_x);
    new(Zeiger_auf_y);
    new(zeiger_ref);
  end;
  S.Read(st_R, sizeof(st_R));
end;

procedure TPosition_Reihe.Store(var S: TStream);
begin
  S.Write(st_R, sizeof(st_R));
end;

constructor TElement_Reihe.Load(var S: TStream);
var 
  P: PElt_Item;
  Darstellung: Byte;
begin
  TElement.Load(S);
  S.Read(Element_anzahl, sizeof(Element_anzahl));
  Element_anzahl_neu := Element_anzahl;{&CK2a:ANZAHL_NEU initialisieren}
  S.Read(Element_anzahlbez, sizeof(Element_anzahlbez));
  S.Read(Leitelement, sizeof(Leitelement));
  {  S.read(polar,sizeof(polar));    ist jetzt in TElement verlagert }
  S.Read(vektorkette, sizeof(vektorkette));
  S.Read(winkel_summe, sizeof(winkel_summe));
  Reihe := new(PCollectionx, init);
  Reihe := PCollection(S.Get);{Laden der Collection}
  P := Reihe^.at(Element_Anzahl - 1);
  Reihe_endpos := P^.s_sR^.st_R.pos_;

  es_s := new(PPosition, init);
  s.Read(es_s^.st, sizeof(es_s^.st));
  with es_s^.st do
  begin
    zeiger_ref := NIL;
    zeiger_auf_x := NIL;
    zeiger_auf_y := NIL;
    if ybez[0] > chr(entry) then ybez := '*';
    if (typ = fixiert) or (typ = referenz) or (typ = mitbewegen) then 
    begin 
      xskaltyp := nicht;
      yskaltyp := nicht 
    end;
    if xskaltyp = nicht then 
    begin 
      xgraphbez_x := '';
      xgraphbez_y := '';
      xskal := ''
    end;
    if yskaltyp = nicht then 
    begin 
      ygraphbez_x := '';
      ygraphbez_y := '';
      yskal := ''
    end;
  end;
  es_markiert := False;
end;{load}

procedure TElement_Reihe.Store(var S: TStream);
begin{store}
  TElement.store(S);
  S.Write(Element_anzahl_neu, sizeof(Element_anzahl_neu));{&CK2b:ANZAHL_NEU statt ANZAHL abspeichern}
  S.Write(Element_anzahlbez, sizeof(Element_anzahlbez));
  S.Write(Leitelement, sizeof(Leitelement));
  {  S.write(polar,sizeof(polar));   ist jetzt in TElement verlagert}
  S.Write(vektorkette, sizeof(vektorkette));
  S.Write(winkel_summe, sizeof(winkel_summe));
  S.Put(Reihe);{Speichern der Collection}
  s.Write(es_s^.st, sizeof(es_s^.st));
end;{store}

constructor TVektor_Reihe.Load(var S: TStream);
begin
  inherited Load(S);
  S.Read(L_SS, sizeof(L_SS));
  S.Read(L_FF, sizeof(L_FF));
  S.Read(res_vek, sizeof(res_vek));
  S.Read(L_SS_breite, sizeof(L_SS_breite));
  S.Read(L_FF_breite, sizeof(L_FF_breite));
  S.Read(res_vek_breite, sizeof(res_vek_breite));
  S.Read(L_SS_farbe, sizeof(L_SS_farbe));
  S.Read(L_FF_farbe, sizeof(L_FF_farbe));
  S.Read(res_vek_farbe, sizeof(res_vek_farbe));
  S.Read(Fuss, sizeof(Fuss));
  S.Read(Spitze, sizeof(Spitze));
  typ := ed_vektor_reihe;
end;{load}

procedure TVektor_Reihe.Store(var S: TStream);
begin{store}
  inherited store(S);
  S.Write(L_SS, sizeof(L_SS));
  S.Write(L_FF, sizeof(L_FF));
  S.Write(res_vek, sizeof(res_vek));
  S.Write(L_SS_breite, sizeof(L_SS_breite));
  S.Write(L_FF_breite, sizeof(L_FF_breite));
  S.Write(res_vek_breite, sizeof(res_vek_breite));
  S.Write(L_SS_farbe, sizeof(L_SS_farbe));
  S.Write(L_FF_farbe, sizeof(L_FF_farbe));
  S.Write(res_vek_farbe, sizeof(res_vek_farbe));
  S.Write(Fuss, sizeof(Fuss));
  S.Write(Spitze, sizeof(Spitze));
end;
{store}
