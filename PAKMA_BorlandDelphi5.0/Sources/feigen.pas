unit feigen;

interface

uses
	Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
  ColorGrd, StdCtrls, ComCtrls, ExtCtrls, Buttons, elemente, fpakout, Spin,
  ImgList, msutils, frpktver, ExtDlgs;

const 
  markiert_farbe = clsilver;
  markiert_stil = bssolid;

type 
  pboolean = ^Boolean;
  Teigenschaftenform = class(TForm)
    lname: TLabel;
    ename: TEdit;
    pceigenschaften: TPageControl;
    tsdarstellung: TTabSheet;
    xfarbe: TGroupBox;
    cgfarbe: TColorGrid;
    llinienfarbe: TLabel;
    lliniendicke: TLabel;
    llinienart: TLabel;
    lfuellfarbe: TLabel;
    blinienfarbe: TSpeedButton;
    bliniendicke: TSpeedButton;
		blinienart: TSpeedButton;
    bfuellfarbe: TSpeedButton;
    xliniendicke: TGroupBox;
    bkeine: TSpeedButton;
    bduenn: TSpeedButton;
    bmittel: TSpeedButton;
    bdick: TSpeedButton;
    bsehrdick: TSpeedButton;
    banderefarbe: TSpeedButton;
    xlinienart: TGroupBox;
    bsolid: TSpeedButton;
    bdash: TSpeedButton;
		bdot: TSpeedButton;
    bdashdot: TSpeedButton;
    bdashdotdot: TSpeedButton;
		Bevel1: TBevel;
    tsp1: TTabSheet;
    tsp2: TTabSheet;
    tsdreieck: TTabSheet;
    babbruch: TButton;
    bok: TButton;
    cfuellfarbe: TCheckBox;
    bDreieckLinks: TSpeedButton;
    bDreieckRechts: TSpeedButton;
    tsBenutzerBitmap: TTabSheet;
    bBenutzerBitmapZuweisen: TSpeedButton;
    bBenutzerBitmapExportieren: TSpeedButton;
		bBenutzerBitmapHorizontalGespiegelt: TSpeedButton;
    bBenutzerBitmapVertikalGespiegelt: TSpeedButton;
    tsFeder: TTabSheet;
    Label3: TLabel;
    eFederBreite: TSpinEdit;
    Label4: TLabel;
    eFederAnzahlStriche: TSpinEdit;
    tsUhr: TTabSheet;
    Label5: TLabel;
    cUhrGekoppeltAn: TComboBox;
    Label6: TLabel;
    tsText: TTabSheet;
    Label8: TLabel;
    Label9: TLabel;
    eTextText: TEdit;
    bTextFett: TSpeedButton;
    eTextSchriftgroesse: TSpinEdit;
    tsBreitpfeil: TTabSheet;
    Label10: TLabel;
    Label11: TLabel;
    Label12: TLabel;
    Label13: TLabel;
    Label14: TLabel;
    Label15: TLabel;
		Label16: TLabel;
    Label17: TLabel;
    Label18: TLabel;
    cBreitpfeilXKomponente: TComboBox;
		cBreitpfeilBreite: TComboBox;
    cBreitpfeilYKomponente: TComboBox;
		pdrehpunkt: TPanel;
    Label19: TLabel;
    Label20: TLabel;
    Label21: TLabel;
    rBreitpfeilDrehungFuss: TRadioButton;
    rBreitpfeilDrehungMitte: TRadioButton;
    eBreitpfeilFaktorX: TEdit;
    eBreitpfeilFaktorY: TEdit;
    eBreitpfeilFaktorBreite: TEdit;
    eBreitpfeilEditierbreite: TSpinEdit;
    eBreitpfeilLaenge: TSpinEdit;
    tsBitmap: TTabSheet;
    Panel1: TPanel;
    bBitmapHorizontalGespiegelt: TSpeedButton;
    bBitmapVertikalGespiegelt: TSpeedButton;
    pBitmapBilder: TPaintBox;
    tsrechteckkette: TTabSheet;
    Label22: TLabel;
    Label23: TLabel;
    eRechteckketteFaktorLaenge: TEdit;
    Label24: TLabel;
    cRechteckketteLiniendicke: TComboBox;
    Label27: TLabel;
    Label28: TLabel;
    cRechteckketteRechteckBreite: TComboBox;
    tsRVP3: TTabSheet;
		tsVektor: TTabSheet;
    Label36: TLabel;
    bVektorNormal: TSpeedButton;
    bVektorDoppelt: TSpeedButton;
    frP2: TfrPunktverbindung;
    frP1: TfrPunktverbindung;
    bVektorNormalMitFuss: TSpeedButton;
    tsReihenvektor: TTabSheet;
		Panel3: TPanel;
    Label34: TLabel;
    Label35: TLabel;
    cRVVektorkette: TCheckBox;
    cRVResVektor: TCheckBox;
    cRVResVektorBreite: TComboBox;
    cRVResVektorFarbe: TComboBox;
    Label25: TLabel;
    Panel4: TPanel;
		cRVSpitze: TCheckBox;
    cRVFuss: TCheckBox;
    rRVKartesisch: TRadioButton;
    rRVPolar: TRadioButton;
    cRVWinkelSummieren: TCheckBox;
    lRVx: TLabel;
    cRVX: TComboBox;
    lRVy: TLabel;
    cRVY: TComboBox;
    eRVFaktorY: TEdit;
    eRVFaktorX: TEdit;
		Label32: TLabel;
    Label33: TLabel;
    cRVAnzahl: TComboBox;
    GroupBox1: TGroupBox;
    bRVBitmapZuweisen: TSpeedButton;
    bRVBitmapLoeschen: TSpeedButton;
    bRVHorizontalGespiegelt: TSpeedButton;
    bRVVertikalGespiegelt: TSpeedButton;
    bRVBitmapExportieren: TSpeedButton;
    Label26: TLabel;
    CRVBreite: TComboBox;
    ldBenutzerBitmapZuweisen: TOpenPictureDialog;
    sdBenutzerBitmapExportieren: TSavePictureDialog;
    cRVSpitzeZuSpitze: TCheckBox;
    cRVFussZuFuss: TCheckBox;
    cRVFFBreite: TComboBox;
    cRVSSBreite: TComboBox;
    cRVSSFarbe: TComboBox;
    cRVFFFarbe: TComboBox;
    eRVBitmapXUrsprung: TSpinEdit;
		eRVBitmapYUrsprung: TSpinEdit;
    lRVBitmapXUrsprung: TLabel;
    lRVBitmapYUrsprung: TLabel;
    lrveinzelvektor: TLabel;
    bRVResVektorFarbe: TSpeedButton;
    bRVSSFarbe: TSpeedButton;
    bRVFFFarbe: TSpeedButton;
    cRVFarbe: TComboBox;
		bRVFarbe: TSpeedButton;
    Label1: TLabel;
    Bevel2: TBevel;
    Label29: TLabel;
		Label37: TLabel;
    crechteckketteanzahl: TComboBox;
    eUhrVollkreis: TEdit;
    Label7: TLabel;
    tsSkala: TTabSheet;
    lSkalaReferenzName: TLabel;
    bSkalaWaehlen: TSpeedButton;
    lSkalaReferenzPunkt: TLabel;
    cSkalaReferenzName: TComboBox;
    cSkalaReferenzPunkt: TComboBox;
    bSkalaElementnamenZeigen: TSpeedButton;
    lSkalaStrichAbstand: TLabel;
    eSkalaStrichAbstand: TEdit;
    cSkalaAutomatischeUnterteilung: TCheckBox;
    xSkalaRichtung: TGroupBox;
    rSkalaXR: TRadioButton;
    rSkalaYP: TRadioButton;
    xSkalaEinheitPosition: TGroupBox;
		rSkalaObenLinks: TRadioButton;
    rSkalaUntenRechts: TRadioButton;
    xSkalaOptionen: TGroupBox;
    cSkalaNullZeichnen: TCheckBox;
    cSkalaUnterteilungMehrZeichnen: TCheckBox;
    Bevel3: TBevel;
		tsVideo: TTabSheet;
    VideoTimer: TTimer;
    lVideo: TLabel;
    bVideoZuweisen: TSpeedButton;
    lFPS: TLabel;
    lFrames: TLabel;
    lFrame: TLabel;
    tbVideoCounter: TTrackBar;
    bRewind: TSpeedButton;
    bStepVor: TSpeedButton;
    bStepZurueck: TSpeedButton;
    bPlay: TSpeedButton;
    cVideoOriginalgroesse: TCheckBox;
    lVideoBreite: TLabel;
    eVideoBreite: TSpinEdit;
    eVideoHoehe: TSpinEdit;
    lVideoHoehe: TLabel;
    VideoLadenDialog: TOpenDialog;
    Label30: TLabel;
    eVideoStartFrame: TSpinEdit;
    bVideoStartFrameUebernehmen: TSpeedButton;
    tsBreitpfeilNeu: TTabSheet;
    cBreitpfeilNeuBreite: TComboBox;
    Label31: TLabel;
    eBreitpfeilNeuFaktorBreite: TEdit;
    Label38: TLabel;
    eBreitpfeilNeuEditierBreite: TSpinEdit;
    eBreitpfeilNeuLaenge: TSpinEdit;
    Label40: TLabel;
    pBreitpfeilNeuDrehung: TPanel;
    Label41: TLabel;
    Label42: TLabel;
    Label43: TLabel;
    rBreitpfeilNeuDrehungFuss: TRadioButton;
    rBreitpfeilNeuDrehungMitte: TRadioButton;
    Label44: TLabel;
    cBreitpfeilNeuLaenge: TCheckBox;
    Label2: TLabel;
		procedure blinienfarbeClick(Sender: TObject);
    procedure bfuellfarbeClick(Sender: TObject);
    procedure bliniendickeClick(Sender: TObject);
    procedure blinienartClick(Sender: TObject);
    procedure FormShow(Sender: TObject);
    procedure cgfarbeChange(Sender: TObject);
    procedure cfuellfarbeClick(Sender: TObject);
		procedure FormCreate(Sender: TObject);
    procedure bsolidClick(Sender: TObject);
    procedure bdashClick(Sender: TObject);
    procedure bmittelClick(Sender: TObject);
    procedure bkeineClick(Sender: TObject);
		procedure bduennClick(Sender: TObject);
    procedure banderefarbeClick(Sender: TObject);
    procedure bDreieckWinkelClick(Sender: TObject);
    procedure enameChange(Sender: TObject);
    procedure tsdarstellungShow(Sender: TObject);
    procedure tsdreieckShow(Sender: TObject);
    procedure bBenutzerBitmapZuweisenClick(Sender: TObject);
		procedure bBenutzerBitmapExportierenClick(Sender: TObject);
		procedure bBenutzerBitmapHorizontalGespiegeltClick(Sender: TObject);
		procedure FormActivate(Sender: TObject);
		procedure eFederBreiteChange(Sender: TObject);
		procedure tsFederShow(Sender: TObject);
		procedure tsUhrShow(Sender: TObject);
		procedure cUhrGekoppeltAnChange(Sender: TObject);
		procedure tsTextShow(Sender: TObject);
		procedure eTextTextChange(Sender: TObject);
		procedure eBreitpfeilFaktorXKeyPress(Sender: TObject; var Key: Char);
		procedure tsBreitpfeilShow(Sender: TObject);
		procedure cBreitpfeilXKomponenteChange(Sender: TObject);
		procedure tsBenutzerBitmapShow(Sender: TObject);
		procedure tsBitmapShow(Sender: TObject);
		procedure pBitmapBilderPaint(Sender: TObject);
		procedure FormDestroy(Sender: TObject);
		procedure pBitmapBilderMouseDown(Sender: TObject; Button: TMouseButton;
			Shift: TShiftState; X, Y: Integer);
		procedure bBitmapHorizontalGespiegeltClick(Sender: TObject);
		procedure tsrechteckketteShow(Sender: TObject);
		procedure eRechteckketteAnzahlChange(Sender: TObject);
		procedure tsRVP3Show(Sender: TObject);
		procedure tsVektorShow(Sender: TObject);
		procedure bVektorNormalClick(Sender: TObject);
		procedure tsp1Show(Sender: TObject);
		procedure pceigenschaftenChange(Sender: TObject);
		procedure frP1bfixiertClick(Sender: TObject);
		procedure frP1bkonstanteformClick(Sender: TObject);
		procedure frP2bfixiertClick(Sender: TObject);
		procedure frP2bkonstanteformClick(Sender: TObject);
		procedure frP1bnachlaeuferClick(Sender: TObject);
		procedure frP2bnachlaeuferClick(Sender: TObject);
		procedure frP2cNachlaeuferElementChange(Sender: TObject);
		procedure frP1cNachlaeuferElementChange(Sender: TObject);
		procedure frP1cNachlaeuferPunktChange(Sender: TObject);
		procedure frP2cNachlaeuferPunktChange(Sender: TObject);
		procedure frP1bNachlaeuferElementnamenZeigenClick(Sender: TObject);
		procedure tsp2Show(Sender: TObject);
		procedure frP1brelativClick(Sender: TObject);
		procedure frP1babsolutClick(Sender: TObject);
		procedure frP2brelativClick(Sender: TObject);
		procedure frP1cdxChange(Sender: TObject);
		procedure frP2cdxChange(Sender: TObject);
		procedure frP2eFaktorDxKeyPress(Sender: TObject; var Key: Char);
		procedure frP2eFaktorDyKeyPress(Sender: TObject; var Key: Char);
		procedure frP1eFaktorDxKeyPress(Sender: TObject; var Key: Char);
		procedure frP1eFaktorDyKeyPress(Sender: TObject; var Key: Char);
		procedure frP2babsolutClick(Sender: TObject);
		procedure FormHide(Sender: TObject);
		procedure tsReihenvektorShow(Sender: TObject);
		procedure frP1cAbsolutRelNullpunktChange(Sender: TObject);
		procedure frP1cAbsolutRelNullpunktPunktChange(Sender: TObject);
		procedure frP1bAbsolutElementnamenZeigenClick(Sender: TObject);
		procedure frP1bAbsolutAbsNullpunktSetzenClick(Sender: TObject);
		procedure frP1bAbsolutRelNullpunktClick(Sender: TObject);
		procedure frP1cAbsolutXInChange(Sender: TObject);
		procedure frP1bAbsolutNullpunktLoeschenClick(Sender: TObject);
		procedure frP1cAbsolutXGraphChange(Sender: TObject);
		procedure frP1cAbsolutYInChange(Sender: TObject);
		procedure frP1cAbsolutXChange(Sender: TObject);
		procedure frP1rAbsolutXBereichClick(Sender: TObject);
		procedure frP1rAbsolutYBereichClick(Sender: TObject);
		procedure frP1cAbsolutYGraphChange(Sender: TObject);
		procedure frP2cAbsolutXChange(Sender: TObject);
		procedure frP2rAbsolutXBereichClick(Sender: TObject);
		procedure frP2cAbsolutXInChange(Sender: TObject);
		procedure frP2cAbsolutXGraphChange(Sender: TObject);
		procedure frP2rAbsolutYBereichClick(Sender: TObject);
		procedure frP2cAbsolutYInChange(Sender: TObject);
		procedure frP2cAbsolutYGraphChange(Sender: TObject);
		procedure frP2bAbsolutElementnamenZeigenClick(Sender: TObject);
		procedure frP2bAbsolutNullpunktLoeschenClick(Sender: TObject);
		procedure frP2bAbsolutAbsNullpunktSetzenClick(Sender: TObject);
		procedure frP2bAbsolutRelNullpunktClick(Sender: TObject);
		procedure frP2cAbsolutRelNullpunktChange(Sender: TObject);
		procedure frP2cAbsolutRelNullpunktPunktChange(Sender: TObject);
		procedure cRVSpitzeClick(Sender: TObject);
		procedure CRVBreiteKeyPress(Sender: TObject; var Key: Char);
		procedure rRVKartesischClick(Sender: TObject);
		procedure cRVAnzahlChange(Sender: TObject);
		procedure bRVBitmapZuweisenClick(Sender: TObject);
		procedure bRVBitmapLoeschenClick(Sender: TObject);
		procedure bRVBitmapExportierenClick(Sender: TObject);
		procedure bRVHorizontalGespiegeltClick(Sender: TObject);
		procedure bRVResVektorFarbeClick(Sender: TObject);
		procedure cRVResVektorFarbeClick(Sender: TObject);
		procedure bRVSSFarbeClick(Sender: TObject);
		procedure cRVSSFarbeClick(Sender: TObject);
		procedure bRVFFFarbeClick(Sender: TObject);
		procedure cRVFFFarbeClick(Sender: TObject);
		procedure bRVFarbeClick(Sender: TObject);
		procedure cRVFarbeClick(Sender: TObject);
		procedure FormResize(Sender: TObject);
		procedure frP1cFixiertBildhintergrundClick(Sender: TObject);
		procedure frP2cFixiertBildhintergrundClick(Sender: TObject);
		procedure frP2bAbsolutWaehlenClick(Sender: TObject);
		procedure frP1bAbsolutWaehlenClick(Sender: TObject);
		procedure frP1bNachlaeuferWaehlenClick(Sender: TObject);
		procedure frP2bNachlaeuferWaehlenClick(Sender: TObject);
		procedure frP2bRelativZuClick(Sender: TObject);
		procedure frP1bRelativZuClick(Sender: TObject);
		procedure frP1cAbsolutAlternativeSkalierungXClick(Sender: TObject);
		procedure frP1cAbsolutAlternativeSkalierungYClick(Sender: TObject);
		procedure frP2cAbsolutAlternativeSkalierungXClick(Sender: TObject);
		procedure frP2cAbsolutAlternativeSkalierungYClick(Sender: TObject);
		procedure frP1rKartesischClick(Sender: TObject);
		procedure frP2rKartesischClick(Sender: TObject);
		procedure tsSkalaShow(Sender: TObject);
		procedure cSkalaReferenzNameChange(Sender: TObject);
		procedure eSkalaStrichAbstandChange(Sender: TObject);
		procedure cSkalaReferenzPunktChange(Sender: TObject);
		procedure frP1cAbsolutXEditChange(Sender: TObject);
		procedure frP1cAbsolutYEditChange(Sender: TObject);
    procedure frP2cAbsolutXEditChange(Sender: TObject);
    procedure frP2cAbsolutYEditChange(Sender: TObject);
    procedure cSkalaAutomatischeUnterteilungClick(Sender: TObject);
    procedure bSkalaWaehlenClick(Sender: TObject);
    procedure babbruchClick(Sender: TObject);
    procedure tsVideoShow(Sender: TObject);
    procedure bVideoZuweisenClick(Sender: TObject);
    procedure cVideoOriginalgroesseClick(Sender: TObject);
    procedure bPlayClick(Sender: TObject);
    procedure bStepZurueckClick(Sender: TObject);
    procedure bStepVorClick(Sender: TObject);
    procedure bRewindClick(Sender: TObject);
    procedure VideoTimerTimer(Sender: TObject);
    procedure tbVideoCounterChange(Sender: TObject);
    procedure bVideoStartFrameUebernehmenClick(Sender: TObject);
    procedure tsBreitpfeilNeuShow(Sender: TObject);
    procedure cBreitpfeilNeuBreiteChange(Sender: TObject);
	private
		fuellfarbe: tcolor;
		nicht_update, First, alt_s_markiert, alt_e_markiert, alt_es_markiert, p1xok, p1yok, p2xok, p2yok, SkalaOK: Boolean;
		bitmaps: array[1..anzahlbitmaps] of record
			bmp: tbitmap;
			x1, x2, y1, y2: Byte;
		end;
		bitmap_nummer, spalte, zeile: Byte;
		endposition: pposition;
		endmarkiert: pboolean;
		position_gesetzt: boolean;
		procedure draw_bitmap(nx, ny: Byte);
		procedure zeichne_element;
		procedure zeichne_linie_glyph(knopf: tspeedbutton; liniendicke: Byte; linienart: tpenstyle);
		procedure frPunktverbindung_init(frP: tfrPunktverbindung);
		procedure SetzeSkalaPunkt(Punkt: TPos_Struct);
		procedure CheckVersatz(ComboBox: TComboBox);
		procedure CheckFest(ComboBox: TComboBox);
		{ Private-Deklarationen }
	public
		verbindung_bezug_index, Skala_Index: Smallint;
    verbindung_bezug_punkt: TVerb_punkt;
    aufruf: (caeigenschaften, cafixiert, carelativ, caabsolut, cakonstanteform, canachlaeufer, casperre_eingaben);
    element: pelement;
		ausgabefenster: tgedit;
    procedure ausgabefenster_paint(dc: hdc);
    function getelementnr(index: Longint): Longint;
		function getelementgraphnr(index: Longint): Longint;
		function getelementgraphbalkennr(index: Longint): Longint;
		function getelementindex(nr: Longint): Longint;
    function getelementgraphindex(nr: Longint): Longint;
    function getelementgraphbalkenindex(nr: Longint): Longint;
		{ Public-Deklarationen }
	end;

var
  eigenschaftenform: Teigenschaftenform;

implementation

uses ffarbe, relem, pakglob, paksave, pakconst, pakobj, pakmain,
  fdebug, pakbalk;

{$R *.DFM}

procedure Teigenschaftenform.blinienfarbeClick(Sender: TObject);
begin
  blinienfarbe.down := True;
  xfarbe.Visible := True;
  xfarbe.Caption := {$ifdef usa}'Line color' {$else} ' Linienfarbe '{$endif};
  nicht_update := True;
  cgfarbe.foregroundindex := cgfarbe.ColorToIndex(element.l_farbe);
  nicht_update := False;
  xliniendicke.Visible := False;
  xlinienart.Visible := False;
end;

procedure Teigenschaftenform.bfuellfarbeClick(Sender: TObject);
begin
  bfuellfarbe.down := True;
  xfarbe.Visible := True;
  xfarbe.Caption := {$ifdef usa}'Fill color' {$else} ' Füllfarbe ' {$endif};
  nicht_update := True;
  cgfarbe.foregroundindex := cgfarbe.ColorToIndex(element.f_farbe);
  nicht_update := False;
  xliniendicke.Visible := False;
  xlinienart.Visible := False;
end;

procedure Teigenschaftenform.bliniendickeClick(Sender: TObject);
begin
  bliniendicke.down := True;
  xfarbe.Visible := False;
  xliniendicke.Visible := True;
  xlinienart.Visible := False;
  case element.liniendicke of
    0:
    begin
			bkeine.down := True;
      bkeineclick(self);
    end;
    1:
    begin
      bduenn.down := True;
      bduennclick(self);
    end;
    2:
    begin
      bmittel.down := True;
      bmittelclick(self);
    end;
    3:
    begin
      bdick.down := True;
      bmittelclick(self);
    end;
    4:
    begin
      bsehrdick.down := True;
      bmittelclick(self);
    end;
  end;
end;

procedure Teigenschaftenform.blinienartClick(Sender: TObject);
begin
  blinienart.down := True;
  xfarbe.Visible := False;
  xliniendicke.Visible := False;
  xlinienart.Visible := True;
	case tpenstyle(element.linienmuster) of
    pssolid:
    begin
      bsolid.down := True;
      bsolidclick(self);
    end;
    psdash:
    begin
      bdash.down := True;
      bdashclick(self);
    end;
		psdot:
    begin
      bdot.down := True;
      bdashclick(self);
    end;
    psdashdot:
    begin
      bdashdot.down := True;
      bdashclick(self);
    end;
    psdashdotdot:
    begin
      bdashdotdot.down := True;
      bdashclick(self);
    end;
  end;
end;

procedure Teigenschaftenform.frPunktverbindung_init(frP: tfrPunktverbindung);
var 
  pz: Longint;
  line, varname: String;
  Source: textfile;
begin
  with frP do
  begin
    crelativdx.Clear;
    crelativdx.items.add('[ 0 ]');
    crelativdy.Clear;
    crelativdy.items.add('[ 0 ]');
    cabsolutx.Clear;
    cabsolutx.items.add(cfest);
		cabsoluty.Clear;
    cabsoluty.items.add(cfest);
    cabsolutxwie.Clear;
    cabsolutywie.Clear;
    assignfile(Source, range_wrkfile);
    {$I-} reset(Source);{$I+}
    if ioresult = 0 then
    begin
      readln(Source, line);
      while not EOF(Source) do
			begin
				readln(Source, line);
        varname := getonlyvarname(COPY(line, 1,entry));
        crelativdx.items.add(trim(varname));
        crelativdy.items.add(trim(varname));
				cabsolutx.items.add(trim(varname));
				cabsoluty.items.add(trim(varname));
				cabsolutxwie.items.add(trim(varname));
				cabsolutywie.items.add(trim(varname));
      end;
      closefile(Source);
		end;
		crelativdx.visible := crelativdx.items.Count > 0;
		crelativdy.visible := crelativdy.items.Count > 0;
    cabsolutx.visible := cabsolutx.items.Count > 0;
    cabsoluty.visible := cabsoluty.items.Count > 0;
    cabsolutxwie.visible := cabsolutxwie.items.Count > 0;
		cabsolutywie.visible := cabsolutywie.items.Count > 0;

		cNachlaeuferElement.Clear;
		cabsolutxin.Clear;
		cabsolutyin.Clear;
		cabsolutrelnullpunkt.Clear;
		cSkalaReferenzName.Clear;
		cSkalaReferenzName.Items.Add('[ no line ]'); {keines} 
		for pz := 0 to ausgabefenster.liste.Count - 1 do
    begin
			if pelement(ausgabefenster.liste.items[pz]).typ in [ed_zlinie..ed_benutzer_bitmap] then cNachlaeuferElement.items.add(pelement(ausgabefenster.liste.items[pz]).Name);
			if pelement(ausgabefenster.liste.items[pz]).typ in [ed_graph, ed_balken] then cabsolutxin.items.add(pelement(ausgabefenster.liste.items[pz]).Name);
			if pelement(ausgabefenster.liste.items[pz]).typ in [ed_graph, ed_balken] then cabsolutyin.items.add(pelement(ausgabefenster.liste.items[pz]).Name);
			if pelement(ausgabefenster.liste.items[pz]).typ in [ed_zlinie..ed_benutzer_bitmap, ed_graph] then cabsolutrelnullpunkt.items.add(pelement(ausgabefenster.liste.items[pz]).Name);
			if pelement(ausgabefenster.liste.items[pz]).typ in [ed_zlinie..ed_benutzer_bitmap] then cSkalaReferenzName.items.add(pelement(ausgabefenster.liste.items[pz]).Name);
		end;
		cNachlaeuferElement.ItemIndex := 0;
		cnachlaeuferelement.visible := cnachlaeuferelement.Items.Count > 0;
		cabsolutxin.ItemIndex := 0;
		cabsolutxin.visible := cabsolutxin.Items.Count > 0;
		rabsolutxin.visible := cabsolutxin.visible;
		cabsolutyin.ItemIndex := 0;
		cabsolutyin.visible := cabsolutyin.Items.Count > 0;
		rabsolutyin.visible := cabsolutyin.visible;
		cabsolutxgraph.Clear;
		cabsolutygraph.Clear;
		cabsolutrelnullpunkt.ItemIndex := 0;
		cabsolutrelnullpunkt.visible := cabsolutrelnullpunkt.Items.Count > 0;
		cSkalaReferenzName.ItemIndex := 0;
		cSkalaReferenzName.visible := cSkalaReferenzName.Items.Count > 1;
	end;
end;

procedure Teigenschaftenform.FormShow(Sender: TObject);
var 
  pz: Longint;
  line, varname: String;
  Source: textfile;
  Neu_Verbindung_Bezug_Punkt: TVerb_Punkt;
begin
	if element.typ = ed_vektor_reihe then
	begin
		lrveinzelvektor.Visible := True;
		endposition := pvektor_reihe(element).es_s;
		endmarkiert := @pvektor_reihe(element).es_markiert;
	end
	else
	begin
		lrveinzelvektor.Visible := False;
		endposition := element.e_s;
		endmarkiert := @element.e_markiert;
	end;
	if aufruf = casperre_eingaben then
	begin
		ausgabefenster.werkzeug := ed_zeiger;
		screen.cursor := crdefault;
		case pakmaform.sperre_eingaben of
			seAbbruch:
				Zeichne_Element;
			seabsnullpunkt:
			begin
				if pceigenschaften.ActivePage = tsp1 then
				begin
					frP1.babsolutabsnullpunktsetzen.down := True;
					frp1.bAbsolutNullpunktLoeschen.visible := True;
					element.s_markiert := alt_s_markiert;
					nicht_update := true;
					if frP1.cAbsolutX.Text = cVersatz then frP1.eAbsolutFaktorX.Text := Strr(Element.Startpos.X - Element.s_s.st.Null.X, 3);
					if frP1.cAbsolutY.Text = cVersatz then frP1.eAbsolutFaktorY.Text := Strr(Element.Startpos.Y - Element.s_s.st.Null.Y, 3);
					nicht_update := false;
				end;
				if pceigenschaften.ActivePage = tsp2 then
				begin
					frP2.babsolutabsnullpunktsetzen.down := True;
					frp2.bAbsolutNullpunktLoeschen.visible := True;
					if element.typ = ed_vektor_reihe then
					begin
						pvektor_reihe(element).es_markiert := alt_es_markiert;
						nicht_update := true;
						if frP2.cAbsolutX.Text = cVersatz then frP2.eAbsolutFaktorX.Text := Strr(PVektor_Reihe(Element).Reihe_Endpos.X - PVektor_Reihe(Element).es_s.st.Null.X, 3);
						if frP2.cAbsolutY.Text = cVersatz then frP2.eAbsolutFaktorY.Text := Strr(PVektor_Reihe(Element).Reihe_Endpos.Y - PVektor_Reihe(Element).es_s.st.Null.Y, 3);
						nicht_update := false;
					end
					else
					begin
						element.e_markiert := alt_e_markiert;
						nicht_update := true;
						if frP2.cAbsolutX.Text = cVersatz then frP2.eAbsolutFaktorX.Text := Strr(Element.Endpos.X - Element.e_s.st.Null.X, 3);
						if frP2.cAbsolutY.Text = cVersatz then frP2.eAbsolutFaktorY.Text := Strr(Element.Endpos.Y - Element.e_s.st.Null.Y, 3);
						nicht_update := false;
					end;
				end;
				Element.Skalierung_festlegen;
				Element.AktualisiereSkalen(AusgabeFenster.Liste);
				zeichne_element;
			end;
			serelnullpunkt:
			begin
				element.markiert := True;
				if pceigenschaften.ActivePage = tsp1 then
				begin
					element.s_s.st.ref_index := verbindung_bezug_index;
					Neu_Verbindung_Bezug_Punkt := Verbindung_Bezug_Punkt;
					frp1.cAbsolutRelNullpunkt.ItemIndex := getelementgraphindex(verbindung_bezug_index);
					frP1cAbsolutRelNullpunktChange(self);
					Verbindung_Bezug_Punkt := Neu_Verbindung_Bezug_Punkt;
					element.s_s.st.ref_punkt := verbindung_bezug_punkt;
					case element.s_s.st.ref_punkt of
						startp: frP1.cabsolutrelnullpunktPunkt.ItemIndex := 0;
						endp: if pelement(ausgabefenster.liste.at(element.s_s.st.ref_index)).typ <> ed_vektor_reihe then frP1.cabsolutrelnullpunktPunkt.ItemIndex := 1
							else frP1.cabsolutrelnullpunktPunkt.ItemIndex := 2;
						reihe_endp: frP1.cabsolutrelnullpunktPunkt.ItemIndex := 1;
					end;
					element.s_markiert := True;
					if element.typ = ed_vektor_reihe then pvektor_reihe(element).es_markiert := False
					else element.e_markiert := False;
					element.setze_relativen_nullpunkt(verbindung_bezug_index, verbindung_bezug_punkt);
					if frP1.cAbsolutX.Text = cVersatz then frP1.eAbsolutFaktorX.Text := Strr(Element.Startpos.X - Element.s_s.st.Null.X, 3);
					if frP1.cAbsolutY.Text = cVersatz then frP1.eAbsolutFaktorY.Text := Strr(Element.Startpos.Y - Element.s_s.st.Null.Y, 3);
					element.s_markiert := alt_s_markiert;
				end;
				if pceigenschaften.ActivePage = tsp2 then
				begin
					endposition.st.ref_index := verbindung_bezug_index;
					Neu_Verbindung_Bezug_Punkt := Verbindung_Bezug_Punkt;
					frp2.cAbsolutRelNullpunkt.ItemIndex := getelementgraphindex(verbindung_bezug_index);
					frP2cAbsolutRelNullpunktChange(self);
					Verbindung_Bezug_Punkt := Neu_Verbindung_Bezug_Punkt;
					endposition.st.ref_punkt := verbindung_bezug_punkt;
					case endposition.st.ref_punkt of
						startp: frP2.cabsolutrelnullpunktPunkt.ItemIndex := 0;
						endp: if pelement(ausgabefenster.liste.at(endposition.st.ref_index)).typ <> ed_vektor_reihe then frP2.cabsolutrelnullpunktPunkt.ItemIndex := 1
							else frP2.cabsolutrelnullpunktPunkt.ItemIndex := 2;
						reihe_endp: frP2.cabsolutrelnullpunktPunkt.ItemIndex := 1;
					end;
					element.s_markiert := False;
					if element.typ = ed_vektor_reihe then pvektor_reihe(element).es_markiert := True
					else element.e_markiert := True;
					element.setze_relativen_nullpunkt(verbindung_bezug_index, verbindung_bezug_punkt);
					if element.typ = ed_vektor_reihe then
					begin
						pvektor_reihe(element).es_markiert := alt_es_markiert;
						if frP2.cAbsolutX.Text = cVersatz then frP2.eAbsolutFaktorX.Text := Strr(PVektor_Reihe(Element).Reihe_Endpos.X - PVektor_Reihe(Element).es_s.st.Null.X, 3);
						if frP2.cAbsolutY.Text = cVersatz then frP2.eAbsolutFaktorY.Text := Strr(PVektor_Reihe(Element).Reihe_Endpos.Y - PVektor_Reihe(Element).es_s.st.Null.Y, 3);
					end
					else
					begin
						element.e_markiert := alt_e_markiert;
						if frP2.cAbsolutX.Text = cVersatz then frP2.eAbsolutFaktorX.Text := Strr(Element.Endpos.X - Element.e_s.st.Null.X, 3);
						if frP2.cAbsolutY.Text = cVersatz then frP2.eAbsolutFaktorY.Text := Strr(Element.Endpos.Y - Element.e_s.st.Null.Y, 3);
					end;
				end;
				Element.Skalierung_festlegen;
				Element.AktualisiereSkalen(AusgabeFenster.Liste);
				zeichne_element;
			end;
			senachlaeufer:
			begin
				element.markiert := True;
				if pceigenschaften.ActivePage = tsp1 then
				begin
					element.s_s.st.ref_index := verbindung_bezug_index;
					Neu_Verbindung_Bezug_Punkt := Verbindung_Bezug_Punkt;
					frp1.cNachlaeuferElement.ItemIndex := getelementindex(verbindung_bezug_index);
					frP1cNachlaeuferElementChange(self);
					Verbindung_Bezug_Punkt := Neu_Verbindung_Bezug_Punkt;
					element.s_s.st.ref_punkt := verbindung_bezug_punkt;
					case element.s_s.st.ref_punkt of
						startp: frP1.cnachlaeuferPunkt.ItemIndex := 0;
						endp: if pelement(ausgabefenster.liste.at(element.s_s.st.ref_index)).typ <> ed_vektor_reihe then frP1.cnachlaeuferPunkt.ItemIndex := 1
							else frP1.cnachlaeuferPunkt.ItemIndex := 2;
						reihe_endp: frP1.cnachlaeuferPunkt.ItemIndex := 1;
					end;
					element.s_markiert := alt_s_markiert;
				end;
				if pceigenschaften.ActivePage = tsp2 then
				begin
					endposition.st.ref_index := verbindung_bezug_index;
					Neu_Verbindung_Bezug_Punkt := Verbindung_Bezug_Punkt;
					frp2.cNachlaeuferElement.ItemIndex := getelementindex(verbindung_bezug_index);
					frP2cNachlaeuferElementChange(self);
					Verbindung_Bezug_Punkt := Neu_Verbindung_Bezug_Punkt;
					endposition.st.ref_punkt := verbindung_bezug_punkt;
					case endposition.st.ref_punkt of
						startp: frP2.cnachlaeuferPunkt.ItemIndex := 0;
						endp: if pelement(ausgabefenster.liste.at(endposition.st.ref_index)).typ <> ed_vektor_reihe then frP2.cnachlaeuferPunkt.ItemIndex := 1
							else frP2.cnachlaeuferPunkt.ItemIndex := 2;
						reihe_endp: frP2.cnachlaeuferPunkt.ItemIndex := 1;
					end;
					if element.typ = ed_vektor_reihe then pvektor_reihe(element).es_markiert := alt_es_markiert
					else element.e_markiert := alt_e_markiert;
				end;
				Element.Skalierung_festlegen;
				Element.AktualisiereSkalen(AusgabeFenster.Liste);
				zeichne_element;
			end;
			seSkalaReferenz:
			begin
				element.markiert := True;
				PSkala(element).ReferenzName := PElement(Ausgabefenster.Liste.Items[verbindung_bezug_index]).Name;
				cSkalaReferenzName.ItemIndex := Maximum(0, cSkalaReferenzName.Items.IndexOf(PSkala(element).ReferenzName));
				cSkalaReferenzNameChange(Self);
				case Verbindung_Bezug_Punkt of
					startp: cSkalaReferenzPunkt.ItemIndex := 0;
					endp: if pelement(ausgabefenster.liste.at(verbindung_bezug_index)).typ <> ed_vektor_reihe then cSkalaReferenzPunkt.ItemIndex := 1
						else cSkalaReferenzPunkt.ItemIndex := 2;
					reihe_endp: cSkalaReferenzPunkt.ItemIndex := 1;
				end;
				cSkalaReferenzPunktChange(Self);
			end;
		end;
		pakmaform.sperre_eingaben := sekeine;
	end
	else
	begin
		p1xok := True;
		p1yok := True;
		p2xok := True;
		p2yok := True;
		SkalaOK := True;
		Element.AltName := Element.Name;
		if bok.enabled then bok.SetFocus;
		case element.typ of
(*		ed_zlinie,ed_zrechteck,ed_kreis: tsDarstellungshow(self);
			ed_dreieck: tsDreieckshow(self);*)
			ed_benutzer_bitmap: tsBenutzerBitmapshow(self);
(*		ed_feder: tsFedershow(self);
			ed_uhr: tsUhrshow(self);
			ed_text: tsTextshow(self);
			ed_pfeil: tsBreitpfeilshow(self);*)
			ed_bitmap: tsBitmapshow(self);
(*		ed_widerstandkette: tsRechteckketteshow(self);
			ed_vektor_reihe: tsReihenvektorshow(self);*)
			ed_video: tsVideoshow(self);
		end;
		First := True;
		nicht_update := False;
		fuellfarbe := clwhite;
		Caption := getElementTypNameFromElement(element) + {$ifdef usa}'-attributes' {$else}'-Eigenschaften'{$endif};
		ename.Text := element.Name;
		zeichne_farbe_glyph(blinienfarbe, element.l_farbe);
		nicht_update := True;
		case element.typ of
			ed_zlinie, ed_feder, ed_text, ed_skala, ed_vektor_reihe:
			begin
				cfuellfarbe.Checked := False;
				cfuellfarbe.visible := False;
			end;
			else
			begin
				cfuellfarbe.Checked := element.f_farbe <> f_keine;
				cfuellfarbe.visible := True;
				zeichne_farbe_glyph(bfuellfarbe, element.f_farbe);
			end;
		end;
		nicht_update := False;
		case element.typ of
			ed_widerstandkette, ed_text:
			begin
				element.liniendicke := 1;
				element.linienmuster := Byte(pssolid);
				lliniendicke.visible := False;
				bliniendicke.visible := False;
				llinienart.visible := False;
				blinienart.visible := False;
			end;
			ed_vektor_reihe:
			begin
				lliniendicke.visible := element.liniendicke <= 4;
				bliniendicke.visible := lliniendicke.visible;
				llinienart.visible := element.liniendicke = 1;
				blinienart.visible := llinienart.visible;
			end;
			else
			begin
				lliniendicke.visible := True;
				bliniendicke.visible := True;
				llinienart.visible := True;
				blinienart.visible := True;
			end;
		end;
		blinienfarbeclick(self);
		zeichne_linie_glyph(bliniendicke, element.liniendicke, pssolid);
		if element.liniendicke <> 1 then
		begin
			llinienart.visible := False;
      blinienart.visible := False;
    end;
    if tpenstyle(element.linienmuster) <> pssolid then
		begin
      crvbreite.visible := False;
      bmittel.visible := False;
      bdick.visible := False;
      bsehrdick.visible := False;
    end;

    zeichne_linie_glyph(blinienart, 1,tpenstyle(element.linienmuster));
    nicht_update := True;

    frPunktverbindung_init(frP1);
		frPunktverbindung_init(frP2);
    cuhrgekoppeltan.Clear;
    cuhrgekoppeltan.items.add('[ konstant ]=1');
    cbreitpfeilxkomponente.Clear;
		cbreitpfeilxkomponente.items.add('[ konstant ]=1');
    cBreitpfeilYKomponente.Clear;
		cbreitpfeilykomponente.items.add('[ konstant ]=1');
		cBreitpfeilBreite.Clear;
		cbreitpfeilBreite.items.add('[ konstant ]=1');
		cBreitpfeilNeuBreite.Clear;
		cbreitpfeilNeuBreite.items.add('[ konstant ]=1');
		crvx.Clear;
		crvx.items.add('[ konstant ]=1');
		crvy.Clear;
		crvy.items.add('[ konstant ]=1');
		crvanzahl.Clear;
		crechteckketteanzahl.Clear;
    assignfile(Source, range_wrkfile);
    {$I-} reset(Source);{$I+}
    if ioresult = 0 then
    begin
			readln(Source, line);
      while not EOF(Source) do
      begin
				readln(Source, line);
				varname := getonlyvarname(COPY(line, 1,entry));
				cuhrgekoppeltan.items.add(trim(varname));
        cbreitpfeilxkomponente.items.add(trim(varname));
				cBreitpfeilYKomponente.items.add(trim(varname));
				cBreitpfeilBreite.items.add(trim(varname));
        cBreitpfeilNeuBreite.items.add(trim(varname));				
				crvx.items.add(trim(varname));
        crvy.items.add(trim(varname));
        crvanzahl.items.add(trim(varname));
        crechteckketteanzahl.items.add(trim(varname));
      end;
			closefile(Source);
    end;
		cuhrgekoppeltan.visible := cuhrgekoppeltan.items.Count > 0;
    cbreitpfeilxkomponente.visible := cbreitpfeilxkomponente.items.Count > 0;
    cbreitpfeilykomponente.visible := cbreitpfeilykomponente.items.Count > 0;
		cbreitpfeilbreite.visible := cbreitpfeilbreite.items.Count > 0;
    cbreitpfeilNeubreite.visible := cbreitpfeilNeubreite.items.Count > 0;		
    crvx.visible := crvx.items.Count > 0;
    crvy.visible := crvy.items.Count > 0;

    case element.s_s.st.typ of
      fixiert: frP1bfixiertclick(self);
			relativ: frP1brelativclick(self);
      absolut:
			begin
				if (element.s_s.st.null_noch_setzen = False) and (element.s_s.st.ref_index = ausgabefenster.liste.IndexOf(Element)) and
        	(((element.typ = ed_vektor_reihe) and (element.s_s.st.ref_punkt = reihe_endp)) or ((element.typ <> ed_vektor_reihe) and (element.s_s.st.ref_punkt = endp))) then
        		frP1brelativzuclick(self)
				else frP1babsolutclick(self);
			end;
      mitbewegen: frP1bkonstanteformclick(self);
      referenz: frP1bnachlaeuferclick(self);
    end;
		case endposition.st.typ of
			fixiert: frP2bfixiertclick(self);
			relativ: frP2brelativclick(self);
			absolut:
			begin
				if (endposition.st.null_noch_setzen = False) and (endposition.st.ref_index = ausgabefenster.liste.IndexOf(Element)) and (endposition.st.ref_punkt = startp) then
					frP2brelativzuclick(self)
				else frP2babsolutclick(self);
			end;
			mitbewegen: frP2bkonstanteformclick(self);
			referenz: frP2bnachlaeuferclick(self);
		end;
		nicht_update := False;
	end;
end;

procedure Teigenschaftenform.cgfarbeChange(Sender: TObject);
begin
  if not nicht_update then
  begin
    if blinienfarbe.down then
    begin
			element.l_farbe := cgfarbe.ForegroundColor;
      zeichne_element;
      zeichne_farbe_glyph(blinienfarbe, element.l_farbe);
    end;
    if bfuellfarbe.down then
    begin
      element.f_farbe := cgfarbe.ForegroundColor;
			zeichne_element;
      zeichne_farbe_glyph(bfuellfarbe, element.f_farbe);
    end;
  end;
end;

procedure Teigenschaftenform.zeichne_element;
begin
  ausgabefenster.neu_zeichnen;
end;

procedure Teigenschaftenform.cfuellfarbeClick(Sender: TObject);
begin
  if bfuellfarbe.down and not cfuellfarbe.Checked then blinienfarbeclick(self);
  lfuellfarbe.enabled := cfuellfarbe.Checked;
  bfuellfarbe.visible := cfuellfarbe.Checked;
  if not nicht_update then
  begin
    if cfuellfarbe.Checked then
    begin
      element.f_farbe := fuellfarbe;
      zeichne_element;
      bfuellfarbeclick(self);
      zeichne_farbe_glyph(bfuellfarbe, element.f_farbe);
    end
    else
    begin
      fuellfarbe := element.f_farbe;
      element.f_farbe := f_keine;
      zeichne_element;
      bfuellfarbe.glyph.FreeImage;
    end;
  end;
end;

procedure Teigenschaftenform.zeichne_linie_glyph(knopf: tspeedbutton; liniendicke: Byte; linienart: tpenstyle);
var 
  tempbitmap: tbitmap;
  dlinks, drechts: Byte;
begin
  if liniendicke = 0 then
  begin
    knopf.Caption := {$ifdef usa}'no line'{$else}'keine'{$endif};
    knopf.Glyph := NIL;
  end
  else
  begin
    knopf.Caption := '';
    tempbitmap := tbitmap.Create;
		tempbitmap.Width := knopf.Width - 4;
    tempbitmap.Height := knopf.Height - 4;
    tempbitmap.canvas.pen.style := linienart;
    tempbitmap.canvas.pen.Width := liniendicke;
    tempbitmap.canvas.pen.color := clblack;
    case liniendicke of
      1:
      begin
        dlinks := 0;
        drechts := 0;
      end;
      2:
      begin
        dlinks := 1;
        drechts := 1;
      end;
      3:
      begin
        dlinks := 1;
        drechts := 2;
      end;
      4:
      begin
        dlinks := 2;
        drechts := 2;
      end;
    end;
    tempbitmap.canvas.moveto(2 + dlinks, tempbitmap.Height div 2);
    tempbitmap.canvas.lineto(tempbitmap.Width - 2 - drechts, tempbitmap.Height div 2);
    knopf.glyph := tempbitmap;
    knopf.numglyphs := 1;
    tempbitmap.Free;
  end;
end;

procedure Teigenschaftenform.FormCreate(Sender: TObject);
var 
  tempbitmap: tbitmap;
  i, pz, pz2: Byte;
begin
  tsdarstellung.Tabvisible := False;
  tsp1.TabVisible := False;
  tsp2.TabVisible := False;
  tsdreieck.TabVisible := False;
  tsbenutzerbitmap.TabVisible := False;
  tsfeder.TabVisible := False;
  tsuhr.TabVisible := False;
  tstext.TabVisible := False;
	tsbreitpfeil.TabVisible := False;
  tsbreitpfeilNeu.TabVisible := False;	
  tsbitmap.TabVisible := False;
  tsrechteckkette.TabVisible := False;
  tsRVP3.TabVisible := False;
  tsReihenvektor.TabVisible := False;
	tsvektor.TabVisible := False;
	tsSkala.TabVisible := False;
	tsVideo.TabVisible := False;

  zeichne_linie_glyph(bsolid, 1,pssolid);
  zeichne_linie_glyph(bdash, 1,psdash);
  zeichne_linie_glyph(bdot, 1,psdot);
  zeichne_linie_glyph(bdashdot, 1,psdashdot);
  zeichne_linie_glyph(bdashdotdot, 1,psdashdotdot);
  zeichne_linie_glyph(bkeine, 0,pssolid);
  zeichne_linie_glyph(bduenn, 1,pssolid);
  zeichne_linie_glyph(bmittel, 2,pssolid);
  zeichne_linie_glyph(bdick, 3,pssolid);
  zeichne_linie_glyph(bsehrdick, 4,pssolid);

  tempbitmap := tbitmap.Create;
  tempbitmap.Width := bDreieckLinks.Width div 2 - 4;
  tempbitmap.Height := bDreieckRechts.Height - 4;
  tempbitmap.canvas.pen.style := pssolid;
  tempbitmap.canvas.pen.Width := 1;
  tempbitmap.canvas.pen.color := clblack;
  tempbitmap.canvas.moveto(2,2);
  tempbitmap.canvas.lineto(tempbitmap.Width - 2,tempbitmap.Height - 2);
  tempbitmap.canvas.lineto(2,tempbitmap.Height - 2);
  tempbitmap.canvas.lineto(2,2);
  bDreieckLinks.glyph := tempbitmap;
  bDreieckLinks.numglyphs := 1;
  tempbitmap.Free;

  tempbitmap := tbitmap.Create;
	tempbitmap.Width := bDreieckRechts.Width div 2 - 4;
  tempbitmap.Height := bDreieckRechts.Height - 4;
  tempbitmap.canvas.pen.style := pssolid;
  tempbitmap.canvas.pen.Width := 1;
  tempbitmap.canvas.pen.color := clblack;
  tempbitmap.canvas.moveto(2,2);
  tempbitmap.canvas.lineto(tempbitmap.Width - 2,2);
  tempbitmap.canvas.lineto(tempbitmap.Width - 2,tempbitmap.Height - 2);
  tempbitmap.canvas.lineto(2,2);
  bDreieckRechts.glyph := tempbitmap;
  bDreieckRechts.numglyphs := 1;
  tempbitmap.Free;

  ldBenutzerBitmapZuweisen.initialdir := pd;
  sdBenutzerBitmapExportieren.initialdir := pd;

  bitmap_nummer := 0;
  for i := 1 to anzahlbitmaps do
  begin
    bitmaps[i].x1 := 0;
    bitmaps[i].x2 := 71;
    bitmaps[i].y1 := 0;
    bitmaps[i].y2 := 71;
    bitmaps[i].bmp := tbitmap.Create;
    bitmaps[i].bmp.loadfromresourcename(Hinstance, Pbitmaps[i]);
    for pz := 0 to bitmaps[i].bmp.Width - 1 do for pz2 := 0 to bitmaps[i].bmp.Height - 1 do
      begin
        if bitmaps[i].x1 = 0 then if bitmaps[i].bmp.canvas.pixels[pz, pz2] <> clwhite then bitmaps[i].x1 := pz;
				if bitmaps[i].bmp.canvas.pixels[pz, pz2] <> clwhite then bitmaps[i].x2 := pz;
      end;
    for pz2 := 0 to bitmaps[i].bmp.Height - 1 do for pz := 0 to bitmaps[i].bmp.Width - 1 do
      begin
				if bitmaps[i].y1 = 0 then if bitmaps[i].bmp.canvas.pixels[pz, pz2] <> clwhite then bitmaps[i].y1 := pz2;
				if bitmaps[i].bmp.canvas.pixels[pz, pz2] <> clwhite then bitmaps[i].y2 := pz2;
			end;
	end;

	temp_Liniendicke := 1;
	temp_Linienmuster := ps_Solid;
	tempbitmap := tbitmap.Create;
	tempbitmap.Width := 80;
	tempbitmap.Height := bVektorNormal.Height - 4;
	zeichne_vektor(tempbitmap.canvas.handle, point(2,tempbitmap.Height div 2), point(79,tempbitmap.Height div 2), 1,clblack, False, True);
	bVektorNormal.glyph := tempbitmap;
	bVektorNormal.numglyphs := 1;
	tempbitmap.Free;

	tempbitmap := tbitmap.Create;
	tempbitmap.Width := 80;
	tempbitmap.Height := bVektorNormalMitFuss.Height - 4;
	zeichne_vektor(tempbitmap.canvas.handle, point(2,tempbitmap.Height div 2), point(79,tempbitmap.Height div 2), 1,clblack, True, True);
	bVektorNormalMitFuss.glyph := tempbitmap;
	bVektorNormalMitFuss.numglyphs := 1;
	tempbitmap.Free;

	tempbitmap := tbitmap.Create;
	tempbitmap.Width := 80;
	tempbitmap.Height := bVektorDoppelt.Height - 4;
	zeichne_vektor_doppelt(tempbitmap.canvas.handle, point(2,tempbitmap.Height div 2), point(79,tempbitmap.Height div 2), clblack, clgray);
	bVektorDoppelt.glyph := tempbitmap;
	bVektorDoppelt.numglyphs := 1;
	tempbitmap.Free;

	tempbitmap := tbitmap.Create;
	tempbitmap.Width := markenbreite;
	tempbitmap.Height := markenbreite;
	z_Marke(tempbitmap.canvas.handle, NIL, fixiert, False, markenbreite div 2, markenbreite div 2, '', False);
	frP1.bfixiert.glyph := tempbitmap;
	frP1.bfixiert.numglyphs := 1;
	frP2.bfixiert.glyph := tempbitmap;
	frP2.bfixiert.numglyphs := 1;
  tempbitmap.Free;

  tempbitmap := tbitmap.Create;
  tempbitmap.Width := markenbreite;
  tempbitmap.Height := markenbreite;
  z_Marke(tempbitmap.canvas.handle, NIL, relativ, False, markenbreite div 2, markenbreite div 2, '', False);
  frP1.brelativ.glyph := tempbitmap;
  frP1.brelativ.numglyphs := 1;
  frP2.brelativ.glyph := tempbitmap;
  frP2.brelativ.numglyphs := 1;
  tempbitmap.Free;

  tempbitmap := tbitmap.Create;
	tempbitmap.Width := markenbreite;
  tempbitmap.Height := markenbreite;
  z_Marke(tempbitmap.canvas.handle, NIL, absolut, False, markenbreite div 2, markenbreite div 2, '', False);
  frP1.babsolut.glyph := tempbitmap;
	frP1.babsolut.numglyphs := 1;
  frP2.babsolut.glyph := tempbitmap;
  frP2.babsolut.numglyphs := 1;
  frP1.brelativzu.glyph := tempbitmap;
  frP1.brelativzu.numglyphs := 1;
  frP2.brelativzu.glyph := tempbitmap;
  frP2.brelativzu.numglyphs := 1;
  tempbitmap.Free;

  tempbitmap := tbitmap.Create;
  tempbitmap.Width := markenbreite;
  tempbitmap.Height := markenbreite;
  z_Marke(tempbitmap.canvas.handle, NIL, mitbewegen, False, markenbreite div 2, markenbreite div 2, '', False);
  frP1.bkonstanteform.glyph := tempbitmap;
  frP1.bkonstanteform.numglyphs := 1;
  frP2.bkonstanteform.glyph := tempbitmap;
  frP2.bkonstanteform.numglyphs := 1;
  tempbitmap.Free;
  tempbitmap := tbitmap.Create;
  tempbitmap.Width := markenbreite;
  tempbitmap.Height := markenbreite;
  z_Marke(tempbitmap.canvas.handle, NIL, referenz, False, markenbreite div 2, markenbreite div 2, '', False);
  frP1.bnachlaeufer.glyph := tempbitmap;
  frP1.bnachlaeufer.numglyphs := 1;
	frP2.bnachlaeufer.glyph := tempbitmap;
  frP2.bnachlaeufer.numglyphs := 1;
  tempbitmap.Free;
end;

procedure Teigenschaftenform.bsolidClick(Sender: TObject);
begin
  crvbreite.visible := True;
  bmittel.visible := True;
  bdick.visible := True;
  bsehrdick.visible := True;
  if not nicht_update then
  begin
    element.linienmuster := Byte(pssolid);
    zeichne_element;
    zeichne_linie_glyph(blinienart, 1,pssolid);
  end;
end;

procedure Teigenschaftenform.bdashClick(Sender: TObject);
begin
  crvbreite.visible := False;
  bmittel.visible := False;
  bdick.visible := False;
  bsehrdick.visible := False;
  if not nicht_update then
  begin
    if Sender = bdash then element.linienmuster := Byte(psdash);
    if Sender = bdot then element.linienmuster := Byte(psdot);
    if Sender = bdashdot then element.linienmuster := Byte(psdashdot);
    if Sender = bdashdotdot then element.linienmuster := Byte(psdashdotdot);
    zeichne_element;
    zeichne_linie_glyph(blinienart, 1,tpenstyle(element.linienmuster));
  end;
end;

procedure Teigenschaftenform.bmittelClick(Sender: TObject);
begin
  llinienart.visible := False;
  blinienart.visible := False;
  if not nicht_update then
  begin
    if Sender = bmittel then element.liniendicke := 2;
    if Sender = bdick then element.liniendicke := 3;
    if Sender = bsehrdick then element.liniendicke := 4;
    zeichne_element;
    zeichne_linie_glyph(bliniendicke, element.liniendicke, pssolid);
  end;
end;

procedure Teigenschaftenform.bkeineClick(Sender: TObject);
begin
  llinienart.visible := False;
  blinienart.visible := False;
  if not nicht_update then
  begin
    element.liniendicke := 0;
    zeichne_element;
    zeichne_linie_glyph(bliniendicke, element.liniendicke, pssolid);
  end;
end;

procedure Teigenschaftenform.bduennClick(Sender: TObject);
begin
  llinienart.visible := True;
  blinienart.visible := True;
  if not nicht_update then
  begin
    element.liniendicke := 1;
    zeichne_element;
    zeichne_linie_glyph(bliniendicke, element.liniendicke, pssolid);
  end;
end;

procedure Teigenschaftenform.banderefarbeClick(Sender: TObject);
begin
  if blinienfarbe.down then
  begin
    farbdialog.Caption := 'Choose line color';
    farbdialog.color := element.l_farbe;
    if farbdialog.showmodal = mrOk then
    begin
      nicht_update := True;
      cgfarbe.foregroundindex := cgfarbe.ColorToIndex(farbdialog.color);
      nicht_update := False;
      element.l_farbe := farbdialog.color;
      zeichne_element;
      zeichne_farbe_glyph(blinienfarbe, element.l_farbe);
    end;
  end
  else
  begin
    farbdialog.Caption := 'Füllfarbe auswählen';
    farbdialog.color := element.f_farbe;
    if farbdialog.showmodal = mrOk then
    begin
      nicht_update := True;
      cgfarbe.foregroundindex := cgfarbe.ColorToIndex(farbdialog.color);
      nicht_update := False;
      element.f_farbe := farbdialog.color;
      zeichne_element;
      zeichne_farbe_glyph(bfuellfarbe, element.f_farbe);
    end;
  end;
end;

procedure Teigenschaftenform.bDreieckWinkelClick(Sender: TObject);
var 
  alt_winkel_links: Boolean;
begin
  if not nicht_update then with pdreieck(element)^ do
    begin
      alt_winkel_links := winkel_links;
      if startpos.x <= endpos.x then winkel_links := bDreieckLinks.down 
      else winkel_links := not bDreieckLinks.down;
      if winkel_links <> alt_winkel_links then
      begin
        zeichne_element;
			end;
		end;
end;

procedure Teigenschaftenform.enameChange(Sender: TObject);
var
	zaehler1, zaehler2: Longint;
	exists: Boolean;
begin
	exists := ename.Text = '';
	for zaehler1 := 0 to pakmaform.ausgaben.Count - 1 do for zaehler2 := 0 to tgedit(pakmaform.ausgaben.items[zaehler1]).liste.Count - 1 do
			if (pelement(tgedit(pakmaform.ausgaben.items[zaehler1]).liste.items[zaehler2]).Name = ename.Text) and (pelement(tgedit(pakmaform.ausgaben.items[zaehler1]).liste.items[zaehler2]) <> element) then
				exists := True;
	if exists then lname.font.color := clred
	else lname.font.color := clwindowtext;
	bok.enabled := not exists and p1xok and p1yok and p2xok and p2yok and SkalaOK;
	if not nicht_update then
	begin
		if not exists then
		begin
			for Zaehler1 := 0 to Ausgabefenster.Liste.Count - 1 do if (PElement(Ausgabefenster.Liste.Items[Zaehler1]).Typ = ed_Skala) and (PSkala(Ausgabefenster.Liste.Items[Zaehler1]).ReferenzName = Element.Name) then
				PSkala(Ausgabefenster.Liste.Items[Zaehler1]).ReferenzName := eName.Text;
			element.Name := ename.Text;
			zeichne_element;
			zaehler1 := getelementindex(ausgabefenster.liste.indexof(element));
			if frp1.cNachlaeuferElement.items.Count > zaehler1 then
			begin
				zaehler2 := frp1.cNachlaeuferElement.ItemIndex;
				frp1.cNachlaeuferElement.Items[zaehler1] := ename.Text;
				frp1.cNachlaeuferElement.update;
				frp1.cNachlaeuferElement.ItemIndex := zaehler2;
				zaehler2 := frp2.cNachlaeuferElement.ItemIndex;
				frp2.cNachlaeuferElement.Items[zaehler1] := ename.Text;
				frp2.cNachlaeuferElement.update;
				frp2.cNachlaeuferElement.ItemIndex := zaehler2;
			end;
			if cSkalaReferenzName.items.Count - 1 > zaehler1 then
			begin
				zaehler2 := cSkalaReferenzName.ItemIndex;
				cSkalaReferenzName.Items[zaehler1 + 1] := ename.Text;
				cSkalaReferenzName.update;
				cSkalaReferenzName.ItemIndex := zaehler2;
			end;
			zaehler1 := getelementgraphindex(ausgabefenster.liste.indexof(element));
			if frp1.cAbsolutRelNullpunkt.items.Count > zaehler1 then
			begin
				zaehler2 := frp1.cAbsolutRelNullpunkt.ItemIndex;
				frp1.cAbsolutRelNullpunkt.Items[zaehler1] := ename.Text;
				frp1.cAbsolutRelNullpunkt.update;
				frp1.cAbsolutRelNullpunkt.ItemIndex := zaehler2;
				zaehler2 := frp2.cAbsolutRelNullpunkt.ItemIndex;
				frp2.cAbsolutRelNullpunkt.Items[zaehler1] := ename.Text;
				frp2.cAbsolutRelNullpunkt.update;
				frp2.cAbsolutRelNullpunkt.ItemIndex := zaehler2;
			end;
		end;
	end;
end;

procedure Teigenschaftenform.tsdarstellungShow(Sender: TObject);
begin
	pceigenschaften.Width := 256;
	clientwidth := pceigenschaften.Width + 16;
	pceigenschaften.Height := 186;
	clientheight := pceigenschaften.Height + 76;
end;

procedure Teigenschaftenform.tsdreieckShow(Sender: TObject);
begin
  pceigenschaften.Width := 256;
  clientwidth := pceigenschaften.Width + 16;
  pceigenschaften.Height := 113;
  clientheight := pceigenschaften.Height + 76;
end;

procedure Teigenschaftenform.bBenutzerBitmapZuweisenClick(Sender: TObject);
var 
  geladen: Boolean;
begin
  screen.cursor := crhourglass;
  if pbenutzer_bitmap(element).bild_datei <> '' then
  begin
    ldBenutzerBitmapZuweisen.InitialDir := getdirfromfile(pbenutzer_bitmap(element).bild_datei);
    ldBenutzerBitmapZuweisen.filename := getnamefromfile(pbenutzer_bitmap(element).bild_datei);
  end
	else
  begin
    ldBenutzerBitmapZuweisen.InitialDir := pd;
    ldBenutzerBitmapZuweisen.filename := '';
  end;
  if ldBenutzerBitmapZuweisen.Execute then
  begin
    if pos('.', ldBenutzerBitmapZuweisen.filename) = 0 then ldBenutzerBitmapZuweisen.filename := ldBenutzerBitmapZuweisen.filename + '.bmp';
    screen.cursor := crhourglass;
    geladen := True;
    if komprimiere(ldBenutzerBitmapZuweisen.filename, td + '\bmp' + stri(pbenutzer_bitmap(element).bitmap_nr) + '.tmp') <> -1 then
		begin
			pbenutzer_bitmap(element).bild_datei := ldBenutzerBitmapZuweisen.filename;
		end
		else geladen := False;
		if not geladen then Messagedlg('Fehler beim Laden des Bildes', mtError, [mbOK], 0)
		else
		begin
			pbenutzer_bitmap(element).maske_erstellen;
			pbenutzer_bitmap(element).alt_horizontal := False;
			pbenutzer_bitmap(element).alt_vertikal := False;
			bBenutzerBitmapHorizontalGespiegelt.down := False;
			bBenutzerBitmapVertikalGespiegelt.down := False;
    end;
    screen.cursor := crdefault;
    zeichne_element;
  end
  else if not fileexists(td + '\bmp' + stri(pbenutzer_bitmap(element).bitmap_nr) + '.tmp') then modalresult := mrCancel;
  screen.cursor := crdefault;
end;

procedure Teigenschaftenform.bBenutzerBitmapExportierenClick(Sender: TObject);
begin
  if pbenutzer_bitmap(element).bild_dc <> 0 then if sdBenutzerBitmapExportieren.Execute then if pos('.', sdBenutzerBitmapExportieren.filename) = 0 then
        entkomprimiere(td + '\bmp' + stri(pbenutzer_bitmap(element).bitmap_nr) + '.tmp', sdBenutzerBitmapExportieren.filename + '.bmp')
      else entkomprimiere(td + '\bmp' + stri(pbenutzer_bitmap(element).bitmap_nr) + '.tmp', sdBenutzerBitmapExportieren.filename)
  end;

procedure Teigenschaftenform.bBenutzerBitmapHorizontalGespiegeltClick(Sender: TObject);
begin
	if not nicht_update then with pbenutzer_bitmap(element)^ do
    begin
      screen.cursor := crhourglass;
			horizontal_gespiegelt := bBenutzerBitmapHorizontalGespiegelt.down;
      vertikal_gespiegelt := bBenutzerBitmapVertikalGespiegelt.down;
      spiegeln(pbenutzer_bitmap(element).alt_horizontal, pbenutzer_bitmap(element).alt_vertikal);
			alt_horizontal := bBenutzerBitmapHorizontalGespiegelt.down;
      alt_vertikal := bBenutzerBitmapVertikalGespiegelt.down;
      zeichne_element;
      screen.cursor := crdefault;
    end;
end;

procedure Teigenschaftenform.FormActivate(Sender: TObject);
var 
  i: Longint;
  tempstring: String;
  procedure setbreite(ein: tcombobox; breite: Integer; auto: Boolean);
  var 
    tempstring: String;
    _str: array[0..entry] of Char;
    c: Word;
    i, maxbreite: Integer;
  begin
    ein.items.Clear;
    maxbreite := 10;
    if auto then ein.items.add('(auto)');
    if breite = 0 then ein.ItemIndex := 0;
		for i := 1 to maxbreite do
    begin
      str(i, tempstring);
      strpcopy(_str, tempstring);
      ein.items.add(_str);
      if i = breite then ein.ItemIndex := ein.items.Count - 1;
		end;
    if (breite > maxbreite) then
    begin
      str(breite, tempstring);
      ein.items.add(tempstring);
      ein.ItemIndex := ein.items.Count - 1;
    end;
	end;
begin
	if (aufruf <> casperre_eingaben) and First then
  begin
    nicht_update := True;
		tsdarstellung.Tabvisible := False;
    tsp1.TabVisible := False;
    tsp2.TabVisible := False;
    tsdreieck.TabVisible := False;
    tsbenutzerbitmap.TabVisible := False;
    tsfeder.TabVisible := False;
    tsuhr.TabVisible := False;
    tstext.TabVisible := False;
		tsbreitpfeil.TabVisible := False;
    tsbreitpfeilNeu.TabVisible := False;		
    tsbitmap.TabVisible := False;
		tsrechteckkette.TabVisible := False;
    tsRVP3.TabVisible := False;
    tsReihenvektor.TabVisible := False;
		tsvektor.TabVisible := False;
		tsSkala.TabVisible := False;
		tsVideo.TabVisible := False;
    case element.typ of
			ed_zlinie, ed_zrechteck, ed_kreis:
      begin
        tsdarstellung.Tabvisible := True;
				tsp1.TabVisible := True;
        tsp2.TabVisible := True;
        pceigenschaften.ActivePage := tsdarstellung;
        tsdarstellungshow(self);
      end;
      ed_dreieck:
			begin
        tsdarstellung.Tabvisible := True;
        tsp1.TabVisible := True;
        tsp2.TabVisible := True;
        tsdreieck.Tabvisible := True;
        pceigenschaften.ActivePage := tsdarstellung;
				tsdarstellungshow(self);
        with Pdreieck(element)^ do bDreieckLinks.down := (winkel_links and (startpos.x <= endpos.x)) or (not winkel_links and (startpos.x > endpos.x));
      end;
			ed_benutzer_bitmap:
			begin
				tsbenutzerbitmap.TabVisible := True;
				tsp1.TabVisible := True;
				pceigenschaften.ActivePage := tsbenutzerbitmap;
				tsBenutzerBitmapshow(self);
				if pbenutzer_bitmap(element).bild_dc = 0 then
				begin
					if not position_gesetzt then
					begin
						position_gesetzt := True;
						left := (pakmaform.Width - Width) div 2 + pakmaform.left;
						top := (pakmaform.Height - Height) div 2 + pakmaform.top;
					end;
					bBenutzerBitmapZuweisenclick(self);
					if not fileexists(td + '\bmp' + stri(pbenutzer_bitmap(element).bitmap_nr) + '.tmp') then
					begin
						modalresult := mrCancel;
						postmessage(handle, wm_close, 0,0);
					end;
				end
				else
				begin
					bBenutzerBitmapHorizontalGespiegelt.down := pbenutzer_bitmap(element).horizontal_gespiegelt;
					bBenutzerBitmapVertikalGespiegelt.down := pbenutzer_bitmap(element).vertikal_gespiegelt;
				end;
			end;
			ed_feder:
			begin
				tsdarstellung.Tabvisible := True;
				tsp1.TabVisible := True;
				tsp2.TabVisible := True;
				tsfeder.TabVisible := True;
				pceigenschaften.ActivePage := tsdarstellung;
				tsdarstellungshow(self);
				with Pfeder(element)^ do
				begin
					eFederBreite.Value := breite;
					eFederAnzahlStriche.Value := strichanzahl;
				end;
			end;
			ed_uhr:
			begin
				tsdarstellung.Tabvisible := True;
				tsp1.TabVisible := True;
				tsuhr.TabVisible := True;
				pceigenschaften.ActivePage := tsdarstellung;
        tsdarstellungshow(self);
        with Puhr(element)^ do
        begin
					if getitemnr(cuhrgekoppeltan, getonlyvarname(e_s.st.xbez)) > 0 then cuhrgekoppeltan.Text := GetOnlyVarArray(e_s.st.xbez)
          else cuhrgekoppeltan.ItemIndex := 0;
          if e_s^.st.xbez = '*' then e_s^.st.f_x := 60;
					eUhrVollkreis.text := strr(e_s^.st.f_x, 3);
					if cUhrGekoppeltAn.items.Count <> 0 then
          begin
            puhr(element).e_s^.st.xbez := cUhrGekoppeltAn.Text;
						puhr(element).e_s^.st.typ := absolut;
					end;
				end;
			end;
			ed_text:
			begin
				tsdarstellung.Tabvisible := True;
				tsp1.TabVisible := True;
				tstext.TabVisible := True;
				pceigenschaften.ActivePage := tsdarstellung;
				tsdarstellungshow(self);
				with Ptext(element)^ do
				begin
					eTextText.Text := zeile;
					eTextSchriftgroesse.Value := schriftgroessewert;
					bTextFett.down := schrift_fett;
				end;
			end;
			ed_skala:
			begin
				tsdarstellung.Tabvisible := True;
				tsp1.TabVisible := True;
				tsp2.TabVisible := True;
				tsSkala.TabVisible := True;
				pceigenschaften.ActivePage := tsdarstellung;
				tsdarstellungshow(self);
				with PSkala(element)^ do
				begin
					cSkalaReferenzName.ItemIndex := Maximum(0, cSkalaReferenzName.Items.IndexOf(ReferenzName));
					cSkalaReferenzNameChange(Self);
					case ReferenzPunkt of
						startp: cSkalaReferenzPunkt.ItemIndex := 0;
						endp: if pelement(ausgabefenster.liste.at(Skala_Index)).typ <> ed_vektor_reihe then cSkalaReferenzPunkt.ItemIndex := 1
							else cSkalaReferenzPunkt.ItemIndex := 2;
						reihe_endp: cSkalaReferenzPunkt.ItemIndex := 1;
					end;
					cSkalaReferenzPunktChange(Self);
					rSkalaXR.Checked := RichtungX or not rSkalaXR.visible;
					rSkalaYP.Checked := not RichtungX and rSkalaYP.visible;
					rSkalaObenLinks.Checked := EinheitPositionObenLinks;
					rSkalaUntenRechts.Checked := not EinheitPositionObenLinks;
					eSkalaStrichAbstand.Text := strr(StrichAbstand, 3);
					cSkalaAutomatischeUnterteilung.Checked := StrichAbstand = 0;
					cSkalaNullZeichnen.Checked := NullZeichnen;
					cSkalaUnterteilungMehrZeichnen.Checked := UnterteilungMehrZeichnen;
					bSkalaElementnamenZeigen.Down := False;
				end;
			end;
			ed_pfeil:
			begin
				tsdarstellung.Tabvisible := True;
				tsp1.TabVisible := True;
				tsbreitpfeil.TabVisible := True;
				pceigenschaften.ActivePage := tsdarstellung;
				tsdarstellungshow(self);
				with Ppfeil(element)^ do
				begin
					if getitemnr(cBreitpfeilXKomponente, getonlyvarname(e_s.st.xbez)) > 0 then cBreitpfeilXKomponente.Text := GetOnlyVarArray(e_s.st.xbez)
					else cBreitpfeilXKomponente.ItemIndex := 0;
					if getitemnr(cBreitpfeilyKomponente, getonlyvarname(e_s.st.ybez)) > 0 then cBreitpfeilyKomponente.Text := GetOnlyVarArray(e_s.st.ybez)
					else cBreitpfeilyKomponente.ItemIndex := 0;
					if (cbreitpfeilbreite.items.indexof(getonlyvarname(trim(breite.Name))) <> -1) or (vali(trim(breite.Name)) <> 0) then cbreitpfeilbreite.Text := trim(breite.Name)
					else cbreitpfeilbreite.ItemIndex := 0;;
					eBreitpfeilFaktorX.Text := strr(e_s^.st.f_xb, 3);
					eBreitpfeilFaktorY.Text := strr(e_s^.st.f_yb, 3);
					eBreitpfeilFaktorBreite.Text := strr(breite_f, 3);
					eBreitpfeilEditierbreite.Value := editierbreite;
					eBreitpfeilLaenge.Value := round(laenge);
					rBreitpfeilDrehungFuss.Checked := not dreh_mitte;
					rBreitpfeilDrehungMitte.Checked := dreh_mitte;
				end;
			end;
			ed_bitmap:
			begin
        tsBitmap.TabVisible := True;
				tsp1.TabVisible := True;
        pceigenschaften.ActivePage := tsBitmap;
        tsBitmapshow(self);
        with Pbitmapx(element)^ do
        begin
					bitmap_nummer := bildnr;
					bBitmapHorizontalGespiegelt.down := horizontal_gespiegelt;
          bBitmapVertikalGespiegelt.down := vertikal_gespiegelt;
          if bitmap_nummer mod 6 = 0 then
          begin
            spalte := 6;
            zeile := bitmap_nummer div 6;
          end
					else
					begin
            spalte := bitmap_nummer mod 6;
						zeile := bitmap_nummer div 6 + 1;
          end;
					pBitmapBilder.repaint;
        end;
			end;
			ed_widerstandkette:
      begin
        tsDarstellung.TabVisible := True;
				tsp1.TabVisible := True;
        tsp2.TabVisible := True;
        tsRechteckkette.TabVisible := True;
        pceigenschaften.ActivePage := tsDarstellung;
				tsdarstellungshow(self);
        with Pwiderstandkette(element)^ do
				begin
					if (crechteckketteanzahl.items.indexof(getonlyvarname(trim(w_anzahlbez))) <> -1) or (vali(trim(w_anzahlbez)) <> 0) then crechteckketteanzahl.Text := trim(w_anzahlbez)
          else crechteckketteanzahl.Text := stri(w_anzahl);
					eRechteckketteFaktorLaenge.Text := strr(f_l, 3);
					if l_auto then setbreite(cRechteckketteLiniendicke, 0,True)
					else setbreite(cRechteckketteLiniendicke, l_breite, True);
					if w_auto then setbreite(cRechteckketteRechteckbreite, 0,True)
          else setbreite(cRechteckketteRechteckbreite, w_breite, True);
        end;
      end;
      ed_vektor_reihe:
      begin
        tsDarstellung.TabVisible := True;
				tsp1.TabVisible := True;
				tsp2.TabVisible := True;
        tsRVP3.TabVisible := True;
				tsReihenvektor.TabVisible := True;
        pceigenschaften.ActivePage := tsDarstellung;
				tsDarstellungshow(self);
				with Pvektor_reihe(element)^ do
        begin
          rrvkartesisch.Checked := not polar;
					rrvpolar.Checked := polar;
          crvwinkelsummieren.Checked := winkel_summe;
          if e_s.st.xbez <> '*' then
          begin
            if (crvx.items.indexof(getonlyvarname(trim(e_s.st.xbez))) <> -1) or (vali(trim(e_s.st.xbez)) <> 0) then crvx.Text := trim(e_s.st.xbez)
						else crvx.ItemIndex := 0;
						if (crvy.items.indexof(getonlyvarname(trim(e_s.st.ybez))) <> -1) or (vali(trim(e_s.st.ybez)) <> 0) then crvy.Text := trim(e_s.st.ybez)
						else crvy.ItemIndex := 0;
            ervfaktorx.Text := strr(e_s.st.f_xb, 3);
						ervfaktory.Text := strr(e_s.st.f_yb, 3);
					end
          else
          begin
						crvx.ItemIndex := 0;
            crvy.ItemIndex := 0;
            ervfaktorx.Text := '1';
            ervfaktory.Text := '1';
          end;
          if (crvanzahl.items.indexof(getonlyvarname(trim(element_anzahlbez))) <> -1) or (vali(trim(element_anzahlbez)) <> 0) then crvanzahl.Text := trim(element_anzahlbez)
          else crvanzahl.Text := stri(Element_anzahl_neu);
					setbreite(crvbreite, liniendicke, False);
					crvbreite.items.insert(0,'0');
					crvbreite.Text := stri(liniendicke);
          setfarbe(crvfarbe, l_farbe);
					setbreite(crvssbreite, l_SS_breite, False);
					setfarbe_andere(crvssfarbe, l_SS_farbe);
          setbreite(crvffbreite, l_FF_breite, False);
					setfarbe_andere(crvfffarbe, l_FF_farbe);
					setbreite(crvresvektorbreite, res_vek_breite, False);
          setfarbe_andere(crvresvektorfarbe, res_vek_farbe);
					crvspitze.Checked := spitze;
          crvfuss.Checked := fuss;
          crvspitzezuspitze.Checked := l_ss;
          crvfusszufuss.Checked := l_ff;
					crvvektorkette.Checked := vektorkette;
					crvresvektor.Checked := res_vek;
					bRVBitmapLoeschen.visible := (bild_datei <> '') and (bild_dc <> 0);
					bRVBitmapExportieren.visible := (bild_datei <> '') and (bild_dc <> 0);
					bRVHorizontalGespiegelt.down := horizontal_gespiegelt;
          bRVHorizontalGespiegelt.visible := (bild_datei <> '') and (bild_dc <> 0);
          bRVVertikalGespiegelt.down := vertikal_gespiegelt;
          bRVVertikalGespiegelt.visible := (bild_datei <> '') and (bild_dc <> 0);
          lRVBitmapXUrsprung.visible := (bild_datei <> '') and (bild_dc <> 0);
          eRVBitmapXUrsprung.Value := xoffset;
          eRVBitmapXUrsprung.visible := (bild_datei <> '') and (bild_dc <> 0);
          lRVBitmapYUrsprung.visible := (bild_datei <> '') and (bild_dc <> 0);
          eRVBitmapYUrsprung.Value := yoffset;
					eRVBitmapYUrsprung.visible := (bild_datei <> '') and (bild_dc <> 0);
				end;
			end;
			ed_vektor:
			begin
				tsDarstellung.TabVisible := True;
				tsp1.TabVisible := True;
				tsp2.TabVisible := True;
				tsVektor.TabVisible := True;
				pceigenschaften.ActivePage := tsDarstellung;
				tsDarstellungshow(self);
				with Pvektor(element)^ do
				begin
					case darstellung of
						0: bVektorNormalmitFuss.down := True;
						1: bVektorNormal.down := True;
						2: bVektorDoppelt.down := True;
					end;
				end;
			end;
			ed_Video:
			begin
				tsp1.TabVisible := True;
				tsVideo.TabVisible := True;
				pceigenschaften.ActivePage := tsVideo;
				tsVideoshow(self);
				PVideo(Element).VideoCounter := PVideo(Element).StartFrame;
				PVideo(Element).cVideo.Seek(PVideo(Element).StartFrame);
				tbVideoCounter.Enabled := PVideo(Element).cVideo.FrameCount > 0;
				if PVideo(Element).cVideo.FrameCount > 0 then tbVideoCounter.Position := Round(100 / PVideo(Element).cVideo.FrameCount * PVideo(Element).VideoCounter)
				else tbVideoCounter.Position := 0;
				lFPS.Enabled := PVideo(Element).cVideo.FrameCount > 0;
				if PVideo(Element).cVideo.FrameCount > 0 then lFPS.Caption := Stri(Round(1000 / PVideo(Element).cVideo.Delay)) + ' Frames pro Sek.' else lFPS.Caption := '- Frames pro Sek.';
				lFrames.Enabled := PVideo(Element).cVideo.FrameCount > 0;
				if PVideo(Element).cVideo.FrameCount > 0 then lFrames.Caption := Stri(PVideo(Element).cVideo.FrameCount) + ' Frames; ' + Strr((PVideo(Element).cVideo.FrameCount - 1) * PVideo(Element).cVideo.Delay / 1000, 2) + 's' else lFrames.Caption := '- Frames; - s';
				lFrame.Enabled := PVideo(Element).cVideo.FrameCount > 0;
				if PVideo(Element).cVideo.FrameCount > 0 then lFrame.Caption := 'Frame ' + Stri(Round(PVideo(Element).VideoCounter)) + '; ' + Strr(PVideo(Element).VideoCounter * PVideo(Element).cVideo.Delay / 1000, 2) + 's' else lFrame.Caption := 'Frame -; - s';
				if PVideo(Element).cVideo.FrameCount > 0 then eVideoStartFrame.MaxValue := PVideo(Element).cVideo.FrameCount - 1 else eVideoStartFrame.MaxValue := 99999;
				eVideoStartFrame.Value := PVideo(Element).StartFrame;
				bPlay.Down := False;
				bPlay.Enabled := PVideo(Element).cVideo.FrameCount > 0;
				bStepZurueck.Enabled := False;
				bStepVor.Enabled := PVideo(Element).VideoCounter < PVideo(Element).cVideo.FrameCount - 1;
				bRewind.Enabled := False;
				if PVideo(Element).cVideo.FrameCount > 0 then
				begin
					lVideo.Caption := 'Dateiname: ' + GetNameFromFile(PVideo(Element).cVideo.FileName);
					eVideoStartFrame.Enabled := True;
					bVideoStartFrameUebernehmen.Enabled := True;
					cVideoOriginalgroesse.Checked := PVideo(Element).cVideo.AutoSize;
					cVideoOriginalgroesse.Enabled := True;
					eVideoBreite.Value := PVideo(Element).cVideo.Width;
					eVideoHoehe.Value := PVideo(Element).cVideo.Height;
					zeichne_element;
				end
				else
				begin
					lVideo.Caption := 'Dateiname:';
					eVideoStartFrame.Enabled := False;
					bVideoStartFrameUebernehmen.Enabled := False;
					cVideoOriginalgroesse.Checked := True;
					cVideoOriginalgroesse.Enabled := False;
					eVideoBreite.Value := 0;
					eVideoHoehe.Value := 0;
					if not position_gesetzt then
					begin
						position_gesetzt := True;
						left := (pakmaform.Width - Width) div 2 + pakmaform.left;
						top := (pakmaform.Height - Height) div 2 + pakmaform.top;
					end;
					bVideoZuweisenclick(self);
					if PVideo(Element).cVideo.FrameCount = 0 then
					begin
						modalresult := mrCancel;
						postmessage(handle, wm_close, 0,0);
					end;
				end;
			end;
			ed_pfeilNeu:
			begin
				tsdarstellung.Tabvisible := True;
				tsp1.TabVisible := True;
				tsp2.TabVisible := True;
				tsbreitpfeilNeu.TabVisible := True;
				pceigenschaften.ActivePage := tsdarstellung;
				tsdarstellungshow(self);
				with PpfeilNeu(element)^ do
				begin
					if (cBreitpfeilNeubreite.items.indexof(getonlyvarname(trim(breite.Name))) <> -1) or (vali(trim(breite.Name)) <> 0) then cBreitpfeilNeubreite.Text := trim(breite.Name)
					else cBreitpfeilNeubreite.ItemIndex := 0;;
					eBreitpfeilNeuFaktorBreite.Text := strr(breite_f, 3);
					eBreitpfeilNeuEditierbreite.Value := editierbreite;
					cBreitpfeilNeuLaenge.Checked := FesteLaenge;
					eBreitpfeilNeuLaenge.Value := round(laenge);
					rBreitpfeilNeuDrehungFuss.Checked := not dreh_mitte;
					rBreitpfeilNeuDrehungMitte.Checked := dreh_mitte;
				end;
			end;
		end;
		nicht_update := False;
		case aufruf of
			caeigenschaften:
			begin
				if element.s_markiert then pceigenschaften.ActivePage := tsP1;
				case element.typ of
					ed_vektor_reihe:
					begin
						if element.e_markiert then pceigenschaften.ActivePage := tsRVP3;
						if pvektor_reihe(element).es_markiert then pceigenschaften.ActivePage := tsP2;
						alt_es_markiert := pvektor_reihe(element).es_markiert;
						pvektor_reihe(element).es_markiert := False;
					end;
					ed_pfeil: if element.e_markiert then pceigenschaften.ActivePage := tsbreitpfeil;
					ed_uhr: if element.e_markiert then pceigenschaften.ActivePage := tsuhr;
					else if element.e_markiert then pceigenschaften.ActivePage := tsP2;
				end;
			end;
			cafixiert:
			begin
				if element.s_markiert then
				begin
					pceigenschaften.ActivePage := tsP1;
					frP1bfixiertClick(self);
				end;
				if element.typ <> ed_vektor_reihe then
				begin
					if element.e_markiert then
					begin
						pceigenschaften.ActivePage := tsP2;
						frP2bfixiertClick(self);
					end;
				end
				else
				begin
					if element.e_markiert then pceigenschaften.ActivePage := tsRVP3;
					if pvektor_reihe(element).es_markiert then
					begin
						pceigenschaften.ActivePage := tsP2;
						frP2bfixiertClick(self);
					end;
				end;
			end;
      carelativ:
			begin
        if element.s_markiert then
				begin
					pceigenschaften.ActivePage := tsP1;
          frP1brelativClick(self);
        end;
        if element.typ <> ed_vektor_reihe then
        begin
          if element.e_markiert then
          begin
            pceigenschaften.ActivePage := tsP2;
						frP2brelativClick(self);
          end;
        end
        else
        begin
          if element.e_markiert then pceigenschaften.ActivePage := tsRVP3;
          if pvektor_reihe(element).es_markiert then
          begin
						pceigenschaften.ActivePage := tsP2;
						frP2brelativClick(self);
          end;
				end;
      end;
      caabsolut:
			begin
        if element.s_markiert then
        begin
					pceigenschaften.ActivePage := tsP1;
          frP1babsolutClick(self);
        end;
        if element.typ <> ed_vektor_reihe then
        begin
          if element.e_markiert then
          begin
            pceigenschaften.ActivePage := tsP2;
						frP2babsolutClick(self);
          end;
				end
				else
        begin
					if element.e_markiert then pceigenschaften.ActivePage := tsRVP3;
          if pvektor_reihe(element).es_markiert then
          begin
            pceigenschaften.ActivePage := tsP2;
            frP2babsolutClick(self);
          end;
				end;
			end;
      cakonstanteform:
			begin
        if element.s_markiert then
        begin
          pceigenschaften.ActivePage := tsP1;
          frP1bkonstanteformClick(self);
        end;
				if element.typ <> ed_vektor_reihe then
        begin
          if element.e_markiert then
          begin
            pceigenschaften.ActivePage := tsP2;
            frP2bkonstanteformClick(self);
          end;
				end
        else
        begin
          if element.e_markiert then pceigenschaften.ActivePage := tsRVP3;
					if pvektor_reihe(element).es_markiert then
          begin
						pceigenschaften.ActivePage := tsP2;
            frP2bkonstanteformClick(self);
          end;
        end;
      end;
      canachlaeufer:
      begin
				if element.s_markiert then
        begin
					pceigenschaften.ActivePage := tsP1;
          element.s_s.st.typ := referenz;
          element.s_s.st.ref_index := ausgabefenster.bezug_index;
					element.s_s.st.ref_punkt := ausgabefenster.bezug_punkt;
          frP1bnachlaeuferClick(self);
        end;
				if element.typ <> ed_vektor_reihe then
				begin
          if element.e_markiert then
          begin
            pceigenschaften.ActivePage := tsP2;
            element.e_s.st.typ := referenz;
            element.e_s.st.ref_index := ausgabefenster.bezug_index;
						element.e_s.st.ref_punkt := ausgabefenster.bezug_punkt;
            frP2bnachlaeuferClick(self);
          end;
        end
				else
        begin
          if element.e_markiert then pceigenschaften.ActivePage := tsRVP3;
          if pvektor_reihe(element).es_markiert then
          begin
            pceigenschaften.ActivePage := tsP2;
            pvektor_reihe(element).es_s.st.typ := referenz;
            pvektor_reihe(element).es_s.st.ref_index := ausgabefenster.bezug_index;
            pvektor_reihe(element).es_s.st.ref_punkt := ausgabefenster.bezug_punkt;
						frP2bnachlaeuferClick(self);
          end;
				end;
			end;
		end;
		alt_s_markiert := element.s_markiert;
		element.s_markiert := False;
		alt_e_markiert := endmarkiert^;
		alt_es_markiert := element.e_markiert;
		endmarkiert^ := False;
    element.e_markiert := False;
    if element.s_s.st.typ = absolut then frP1cAbsolutXChange(self);
    if endposition.st.typ = absolut then frP2cAbsolutXChange(self);
		if not position_gesetzt then
		begin
			position_gesetzt := True;
			left := (pakmaform.Width - Width) div 2 + pakmaform.left;
			top := (pakmaform.Height - Height) div 2 + pakmaform.top;
		end;
		zeichne_element;
		frp1.bRelativZu.visible := tsp2.TabVisible;
		frp1.bkonstanteform.visible := tsp2.TabVisible;
	end
	else First := False;
end;

procedure Teigenschaftenform.eFederBreiteChange(Sender: TObject);
begin
	if not nicht_update then with pfeder(element)^ do
    begin
			eFederBreite.Value := maximum(eFederBreite.MinValue, minimum(eFederBreite.MaxValue, eFederBreite.Value));
      breite := eFederBreite.Value;
      eFederAnzahlStriche.Value := maximum(eFederAnzahlStriche.MinValue, minimum(eFederAnzahlStriche.MaxValue, eFederAnzahlStriche.Value));
      strichanzahl := eFederAnzahlStriche.Value;
      zeichne_element;
    end;
end;

procedure Teigenschaftenform.tsFederShow(Sender: TObject);
begin
  pceigenschaften.Width := 256;
  clientwidth := pceigenschaften.Width + 16;
  pceigenschaften.Height := 102;
  clientheight := pceigenschaften.Height + 76;
end;

procedure Teigenschaftenform.tsUhrShow(Sender: TObject);
begin
  pceigenschaften.Width := 206;
  clientwidth := pceigenschaften.Width + 16;
  pceigenschaften.Height := 93;
  clientheight := pceigenschaften.Height + 76;
end;

procedure Teigenschaftenform.cUhrGekoppeltAnChange(Sender: TObject);
begin
	if not nicht_update then with puhr(element)^ do
		begin
			e_s^.st.typ := absolut;
			e_s^.st.xbez := cUhrGekoppeltAn.Text;
			e_s^.st.f_x := valr(eUhrVollkreis.text);
			Element.Skalierung_festlegen;
			Element.AktualisiereSkalen(AusgabeFenster.Liste);
		end;
end;

procedure Teigenschaftenform.tsTextShow(Sender: TObject);
begin
  pceigenschaften.Width := 256;
  clientwidth := pceigenschaften.Width + 16;
  pceigenschaften.Height := 97;
  clientheight := pceigenschaften.Height + 76;
end;

procedure Teigenschaftenform.eTextTextChange(Sender: TObject);
begin
  if not nicht_update then with ptext(element)^ do
    begin
      strpcopy(zeile, eTextText.Text);
      strpcopy(schriftgroesse, stri(maximum(eTextSchriftgroesse.MinValue, minimum(eTextSchriftgroesse.MaxValue, eTextSchriftgroesse.Value))));
      schriftgroessewert := maximum(eTextSchriftgroesse.MinValue, minimum(eTextSchriftgroesse.MaxValue, eTextSchriftgroesse.Value));
      schrift_fett := bTextFett.down;
      zeichne_element;
    end;
end;

procedure Teigenschaftenform.eBreitpfeilFaktorXKeyPress(Sender: TObject;
  var Key: Char);
begin
	if not (key in ['0'..'9', '+', '-']) then
	begin
		if (key = ',') or (key = '.') then key := '.'
		else if Ord(key) <> 8 then key := chr(0);
	end;
end;

procedure Teigenschaftenform.tsBreitpfeilShow(Sender: TObject);
begin
	pceigenschaften.Width := 268;
  clientwidth := pceigenschaften.Width + 16;
  pceigenschaften.Height := 191;
  clientheight := pceigenschaften.Height + 76;
end;

procedure Teigenschaftenform.cBreitpfeilXKomponenteChange(Sender: TObject);
begin
	if not nicht_update then with ppfeil(element)^ do
		begin
			eBreitpfeilEditierbreite.Value := maximum(eBreitpfeilEditierbreite.MinValue, minimum(eBreitpfeilEditierbreite.MaxValue, eBreitpfeilEditierbreite.Value));
			eBreitpfeilLaenge.Value := maximum(eBreitpfeilLaenge.MinValue, minimum(eBreitpfeilLaenge.MaxValue, eBreitpfeilLaenge.Value));
			E_S^.ST.Typ := Absolut;
			e_s^.st.xbez := trim(cBreitpfeilXKomponente.Text);
			e_s^.st.f_xb := valr(eBreitpfeilFaktorX.Text);
			e_s^.st.ybez := trim(cBreitpfeilYKomponente.Text);
			e_s^.st.f_yb := valr(eBreitpfeilFaktorY.Text);
			breite.Name := trim(cBreitpfeilBreite.Text);
			breite_f := valr(eBreitpfeilFaktorBreite.Text);
			editierbreite := eBreitpfeilEditierbreite.Value;
			alter_wert := editierbreite;
			laenge := eBreitpfeilLaenge.Value;
			dreh_mitte := rBreitpfeilDrehungMitte.Checked;
			zeichne_element;
			Element.Skalierung_festlegen;
			Element.AktualisiereSkalen(AusgabeFenster.Liste);
		end;
end;

procedure Teigenschaftenform.tsBenutzerBitmapShow(Sender: TObject);
begin
	pceigenschaften.Width := 256;
  clientwidth := pceigenschaften.Width + 16;
  pceigenschaften.Height := 88;
  clientheight := pceigenschaften.Height + 76;
end;

procedure Teigenschaftenform.tsBitmapShow(Sender: TObject);
begin
  pceigenschaften.Width := 489;
  clientwidth := pceigenschaften.Width + 16;
  pceigenschaften.Height := 462;
  clientheight := pceigenschaften.Height + 76;
end;

procedure Teigenschaftenform.pBitmapBilderPaint(Sender: TObject);
var 
  i, i2, bitmapnr: Byte;
  dx, dy: Shortint;
begin
	pBitmapBilder.canvas.brush.style := bssolid;
  pBitmapBilder.canvas.brush.color := clwhite;
  pBitmapBilder.canvas.pen.color := clwhite;
  pBitmapBilder.canvas.pen.style := pssolid;
  pBitmapBilder.canvas.rectangle(0,0,pBitmapBilder.Width, pBitmapBilder.Height);
	pBitmapBilder.canvas.pen.color := clblack;
  for i := 1 to 5 do
  begin
    pBitmapBilder.canvas.moveto(i * 77,0);
    pBitmapBilder.canvas.lineto(i * 77,pBitmapBilder.Height);
  end;
  for i := 1 to 4 do
  begin
    pBitmapBilder.canvas.moveto(0,i * 77);
    pBitmapBilder.canvas.lineto(pBitmapBilder.Width, i * 77);
  end;
  for i := 1 to 6 do for i2 := 1 to 5 do
    begin
      bitmapnr := i + (i2 - 1) * 6;
      if bitmapnr <= anzahlbitmaps then draw_bitmap(i, i2);
    end;
  pBitmapBilder.canvas.brush.style := markiert_stil;
	pBitmapBilder.canvas.brush.color := markiert_farbe;
  pBitmapBilder.canvas.pen.color := markiert_farbe;
  pBitmapBilder.canvas.pen.style := psclear;
  if bitmap_nummer <> 0 then
  begin
    if spalte = 1 then dx := -1 
		else dx := 0;
    if zeile = 1 then dy := -1 
    else dy := 0;
    pBitmapBilder.canvas.rectangle((spalte - 1) * 77 + 1 + dx, (zeile - 1) * 77 + 1 + dy, spalte * 77 + 1,zeile * 77 + 1);
    draw_bitmap(spalte, zeile);
  end;
end;

procedure Teigenschaftenform.FormDestroy(Sender: TObject);
var 
  i: Byte;
begin
  for i := 1 to anzahlbitmaps do bitmaps[i].bmp.Free;
end;

procedure Teigenschaftenform.pBitmapBilderMouseDown(Sender: TObject;
  Button: TMouseButton; Shift: TShiftState; X, Y: Integer);
var 
  bitmapnr, alt_bitmap_nummer: Byte;
  dx, dy: Shortint;
begin
  if button = mbleft then if shift = [ssdouble] then modalresult := mrOk 
		else
    begin
      alt_bitmap_nummer := bitmap_nummer;
      pBitmapBilder.canvas.brush.style := bssolid;
      pBitmapBilder.canvas.brush.color := clwhite;
      pBitmapBilder.canvas.pen.color := clwhite;
			pBitmapBilder.canvas.pen.style := psclear;
      if bitmap_nummer <> 0 then
      begin
        if spalte = 1 then dx := -1 
        else dx := 0;
        if zeile = 1 then dy := -1 
        else dy := 0;
        pBitmapBilder.canvas.rectangle((spalte - 1) * 77 + 1 + dx, (zeile - 1) * 77 + 1 + dy, spalte * 77 + 1,zeile * 77 + 1);
        draw_bitmap(spalte, zeile);
      end;
      pBitmapBilder.canvas.brush.style := markiert_stil;
      pBitmapBilder.canvas.brush.color := markiert_farbe;
      pBitmapBilder.canvas.pen.color := markiert_farbe;
      spalte := roundup(x, 77);
      zeile := roundup(y, 77);
      bitmapnr := spalte + (zeile - 1) * 6;
      if bitmapnr <= anzahlbitmaps then
      begin
        bitmap_nummer := bitmapnr;
        if spalte = 1 then dx := -1 
        else dx := 0;
        if zeile = 1 then dy := -1 
				else dy := 0;
        pBitmapBilder.canvas.rectangle((spalte - 1) * 77 + 1 + dx, (zeile - 1) * 77 + 1 + dy, spalte * 77 + 1,zeile * 77 + 1);
        draw_bitmap(spalte, zeile);
      end;
      if alt_bitmap_nummer <> bitmap_nummer then
      begin
				bBitmapHorizontalGespiegelt.down := False;
        bBitmapVertikalGespiegelt.down := False;
        bBitmapHorizontalGespiegeltClick(self);
      end;
    end;
end;

procedure Teigenschaftenform.draw_bitmap(nx, ny: Byte);
var 
  bitmapnr: Byte;
begin
  bitmapnr := nx + (ny - 1) * 6;
  pBitmapBilder.canvas.brushcopy(rect(3 + (nx - 1) * 77 + (71 - bitmaps[bitmapnr].x2 + bitmaps[bitmapnr].x1)div 2, 3 + (ny - 1) * 77 + (71 - bitmaps[bitmapnr].y2 + bitmaps[bitmapnr].y1)div 2,
    5 + (nx - 1) * 77 + (71 - bitmaps[bitmapnr].x2 + bitmaps[bitmapnr].x1) div 2 + bitmaps[bitmapnr].x2 - bitmaps[bitmapnr].x1,
    5 + (ny - 1) * 77 + (71 - bitmaps[bitmapnr].y2 + bitmaps[bitmapnr].y1) div 2 + bitmaps[bitmapnr].y2 - bitmaps[bitmapnr].y1),
    bitmaps[bitmapnr].bmp, rect(bitmaps[bitmapnr].x1 - 1,bitmaps[bitmapnr].y1 - 1,bitmaps[bitmapnr].x2 + 1,bitmaps[bitmapnr].y2 + 1), clwhite);
end;

procedure Teigenschaftenform.bBitmapHorizontalGespiegeltClick(Sender: TObject);
begin
  if not nicht_update then with pbitmapx(element)^ do
    begin
			bildnr := bitmap_nummer;
      horizontal_gespiegelt := bBitmapHorizontalGespiegelt.down;
      vertikal_gespiegelt := bBitmapVertikalGespiegelt.down;
      breite := bitmaps[bildnr].x2 + 1;
      hoehe := bitmaps[bildnr].y2 + 1;
			maske_erstellen;
			zeichne_element;
		end;
end;

procedure Teigenschaftenform.tsrechteckketteShow(Sender: TObject);
begin
  pceigenschaften.Width := 256;
  clientwidth := pceigenschaften.Width + 16;
  pceigenschaften.Height := 170;
  clientheight := pceigenschaften.Height + 76;
end;

procedure Teigenschaftenform.eRechteckketteAnzahlChange(Sender: TObject);
var 
  error, anzahl: Integer;
begin
  if not nicht_update then with pwiderstandkette(element)^ do
    begin
      val(cRechteckketteAnzahl.Text, anzahl, error);
      if error = 0 then w_anzahl := maximum(0,vali(cRechteckketteAnzahl.Text));
      w_anzahlbez := cRechteckketteAnzahl.Text;
      f_l := valr(eRechteckketteFaktorLaenge.Text);
			if f_l < 0 then f_l := 0;
      if f_l > 1.5 then f_l := 1.5;
      l_breite := vali(cRechteckketteLiniendicke.Text);
      l_auto := l_breite = 0;
      w_breite := vali(cRechteckketteRechteckBreite.Text);
      w_auto := w_breite = 0;
      get_autobreite;
			zeichne_element;
    end;
end;

procedure Teigenschaftenform.tsRVP3Show(Sender: TObject);
begin
	pceigenschaften.Width := 286;
	clientwidth := pceigenschaften.Width + 16;
	pceigenschaften.Height := 190;
	clientheight := pceigenschaften.Height + 76;
end;

procedure Teigenschaftenform.tsVektorShow(Sender: TObject);
begin
	pceigenschaften.Width := 256;
  clientwidth := pceigenschaften.Width + 16;
  pceigenschaften.Height := 134;
  clientheight := pceigenschaften.Height + 76;
end;

procedure Teigenschaftenform.bVektorNormalClick(Sender: TObject);
begin
	if not nicht_update then with pvektor(element)^ do
    begin
      if bVektorNormalmitFuss.down then darstellung := 0;
      if bVektorNormal.down then darstellung := 1;
      if bVektorDoppelt.down then darstellung := 2;
      zeichne_element;
    end;
end;

procedure Teigenschaftenform.tsp1Show(Sender: TObject);
begin
	case element^.s_s.st.typ of
    fixiert: pceigenschaften.Width := 116 + frP1.xfixiert.Width;
    mitbewegen: pceigenschaften.Width := 116 + frP1.xkonstanteform.Width;
		relativ: pceigenschaften.Width := 116 + frP1.xrelativ.Width;
		absolut: pceigenschaften.Width := 116 + frP1.xabsolut.Width;
    referenz: pceigenschaften.Width := 116 + frP1.xnachlaeufer.Width;
  end;
  clientwidth := pceigenschaften.Width + 16;
	pceigenschaften.Height := 258;
  clientheight := pceigenschaften.Height + 76;
	frP1.bNachlaeuferElementnamenZeigen.down := False;
	frp1.cFixiertBildhintergrund.visible := ((element.typ in [ed_bitmap, ed_text, ed_benutzer_bitmap]) or (element.e_s.st.typ = fixiert)) and
		not (element.Typ in [ed_vektor, ed_pfeil, ed_pfeilNeu, ed_vektor_reihe, ed_uhr, ed_skala, ed_video]);
	frp1.lFixiertBildhintergrund.visible := ((element.typ in [ed_bitmap, ed_text, ed_benutzer_bitmap]) or (element.e_s.st.typ = fixiert)) and
		not (element.Typ in [ed_vektor, ed_pfeil, ed_pfeilNeu, ed_vektor_reihe, ed_uhr, ed_skala, ed_video]);
  frp1.cFixiertBildhintergrund.Checked := element.in_hintergrund_zeichnen;
end;

procedure Teigenschaftenform.ausgabefenster_paint(dc: hdc);
var 
  pz, alt_graphx, alt_graphy: Longint;
  temp_markiert: Boolean;
begin
  with element^ do
	begin
    if pceigenschaften.ActivePage = tsP1 then
		begin
			z_marke(DC, fparent, s_s^.st.typ, True, startpos.x, startpos.y, 'P1', True);
			if s_s.st.typ = referenz then
			begin
				if frP1.bNachlaeuferElementnamenZeigen.down then for pz := 0 to ausgabefenster.liste^.Count - 1 do pelement(ausgabefenster.liste^.items[pz]).zeichne_elementname(dc);
				case s_s.st.ref_punkt of
					startp: z_marke(DC, fparent, referenz, True, pelement(ausgabefenster.liste.items[s_s.st.ref_index]).startpos.x, pelement(ausgabefenster.liste.items[s_s.st.ref_index]).startpos.y, '(P1)', True);
					endp: if pelement(ausgabefenster.liste.items[s_s.st.ref_index]).typ <> ed_vektor_reihe then z_marke(DC, fparent, referenz, True,
								pelement(ausgabefenster.liste.items[s_s.st.ref_index]).endpos.x, pelement(ausgabefenster.liste.items[s_s.st.ref_index]).endpos.y, '(P2)', True)
						else z_marke(DC, fparent, referenz, True, pelement(ausgabefenster.liste.items[s_s.st.ref_index]).endpos.x, pelement(ausgabefenster.liste.items[s_s.st.ref_index]).endpos.y, '(P3)', True);
					reihe_endp: z_marke(DC, fparent, referenz, True, pvektor_reihe(ausgabefenster.liste.items[s_s.st.ref_index]).reihe_endpos.x,
							pvektor_reihe(ausgabefenster.liste.items[s_s.st.ref_index]).reihe_endpos.y,
							'(P2)', True);
				end;
				temp_markiert := s_markiert;
				s_markiert := True;
				zeichne_nachlaeufer(dc);
				s_markiert := temp_markiert;
			end;
			if s_s.st.typ = absolut then
			begin
				if frP1.babsolutElementnamenZeigen.down then for pz := 0 to ausgabefenster.liste^.Count - 1 do pelement(ausgabefenster.liste^.items[pz]).zeichne_elementname(dc);
				if not s_s^.st.null_noch_setzen and (s_s.st.ref_index <> -1) then
				begin
          if pelement(ausgabefenster.liste.items[s_s.st.ref_index]).typ <> ed_graph then case s_s.st.ref_punkt of
              startp: z_marke(DC, fparent, referenz, True, pelement(ausgabefenster.liste.items[s_s.st.ref_index]).startpos.x, pelement(ausgabefenster.liste.items[s_s.st.ref_index]).startpos.y, '(P1)', True);
              endp: if pelement(ausgabefenster.liste.items[s_s.st.ref_index]).typ <> ed_vektor_reihe then z_marke(DC, fparent, referenz, True,
                    pelement(ausgabefenster.liste.items[s_s.st.ref_index]).endpos.x, pelement(ausgabefenster.liste.items[s_s.st.ref_index]).endpos.y, '(P2)', True)
								else z_marke(DC, fparent, referenz, True, pelement(ausgabefenster.liste.items[s_s.st.ref_index]).endpos.x, pelement(ausgabefenster.liste.items[s_s.st.ref_index]).endpos.y, '(P3)', True);
							reihe_endp: z_marke(DC, fparent, referenz, True, pvektor_reihe(ausgabefenster.liste.items[s_s.st.ref_index]).reihe_endpos.x,
                  pvektor_reihe(ausgabefenster.liste.items[s_s.st.ref_index]).reihe_endpos.y,
                  '(P2)', True);
            end;
        end;
        temp_markiert := s_markiert;
        s_markiert := True;
        zeichne_nullpunkt(dc, nur_S);
        s_markiert := temp_markiert;
        alt_graphx := ausgabefenster.Bezug_graphx;
        alt_graphy := ausgabefenster.Bezug_graphy;
        ausgabefenster.bezug_graphx := -1;
        ausgabefenster.bezug_graphy := -1;
				if frP1.rabsolutxin.Checked and (frp1.cabsolutx.text <> cversatz) then
				begin
					ausgabefenster.bezug_graphx := getelementgraphbalkennr(frP1.cAbsolutXIn.ItemIndex);
					pelement(ausgabefenster.liste.items[ausgabefenster.bezug_graphx]).zeichne_marken(dc);
				end
				else ausgabefenster.bezug_graphx := -1;
				if frP1.rabsolutyin.Checked and (frp1.cabsoluty.text <> cversatz) then
				begin
					ausgabefenster.bezug_graphy := getelementgraphbalkennr(frP1.cAbsolutyIn.ItemIndex);
					pelement(ausgabefenster.liste.items[ausgabefenster.bezug_graphy]).zeichne_marken(dc);
				end
				else ausgabefenster.bezug_graphy := -1;
				ausgabefenster.Bezug_graphx := alt_graphx;
				ausgabefenster.Bezug_graphy := alt_graphy;
			end;
		end
		else z_marke(DC, fparent, s_s^.st.typ, False, startpos.x, startpos.y, 'P1', True);
		if not (typ in [ed_bitmap, ed_benutzer_bitmap, ed_text, ed_pfeil, ed_video]) then if pceigenschaften.ActivePage = tsP2 then
			begin
        if element.typ <> ed_vektor_reihe then z_marke(DC, fparent, endposition^.st.typ, True, endpos.x, endpos.y, 'P2', True)
        else z_marke(DC, fparent, pvektor_reihe(element).es_s^.st.typ, True, pvektor_reihe(element).reihe_endpos.x, pvektor_reihe(element).reihe_endpos.y, 'P2', True);
				if endposition.st.typ = referenz then
        begin
          if frP2.bNachlaeuferElementnamenZeigen.down or frP2.babsolutElementnamenZeigen.down then for pz := 0 to ausgabefenster.liste^.Count - 1 do
              pelement(ausgabefenster.liste^.items[pz]).zeichne_elementname(dc);
          case endposition.st.ref_punkt of
            startp: z_marke(DC, fparent, referenz, True, pelement(ausgabefenster.liste.items[endposition.st.ref_index]).startpos.x,
                pelement(ausgabefenster.liste.items[endposition.st.ref_index]).startpos.y, '(P1)', True);
            endp: if pelement(ausgabefenster.liste.items[endposition.st.ref_index]).typ <> ed_vektor_reihe then
								z_marke(DC, fparent, referenz, True, pelement(ausgabefenster.liste.items[endposition.st.ref_index]).endpos.x, pelement(ausgabefenster.liste.items[endposition.st.ref_index]).endpos.y, '(P2)', True)
              else z_marke(DC, fparent, referenz, True, pelement(ausgabefenster.liste.items[endposition.st.ref_index]).endpos.x, pelement(ausgabefenster.liste.items[endposition.st.ref_index]).endpos.y,
                  '(P3)', True);
            reihe_endp: z_marke(DC, fparent, referenz, True, pvektor_reihe(ausgabefenster.liste.items[endposition.st.ref_index]).reihe_endpos.x,
                pvektor_reihe(ausgabefenster.liste.items[endposition.st.ref_index]).reihe_endpos.y, '(P2)', True);
          end;
          temp_markiert := endmarkiert^;
          endmarkiert^ := True;
          zeichne_nachlaeufer(dc);
          endmarkiert^ := temp_markiert;
        end;
        if endposition.st.typ = absolut then
        begin
					if frP2.babsolutElementnamenZeigen.down then for pz := 0 to ausgabefenster.liste^.Count - 1 do pelement(ausgabefenster.liste^.items[pz]).zeichne_elementname(dc);
					if not s_s^.st.null_noch_setzen and (endposition.st.ref_index <> -1) then case endposition.st.ref_punkt of
							startp: z_marke(DC, fparent, referenz, True, pelement(ausgabefenster.liste.items[endposition.st.ref_index]).startpos.x,
									pelement(ausgabefenster.liste.items[endposition.st.ref_index]).startpos.y, '(P1)', True);
							endp: if pelement(ausgabefenster.liste.items[endposition.st.ref_index]).typ <> ed_vektor_reihe then
									z_marke(DC, fparent, referenz, True, pelement(ausgabefenster.liste.items[endposition.st.ref_index]).endpos.x, pelement(ausgabefenster.liste.items[endposition.st.ref_index]).endpos.y, '(P2)', True)
								else z_marke(DC, fparent, referenz, True, pelement(ausgabefenster.liste.items[endposition.st.ref_index]).endpos.x, pelement(ausgabefenster.liste.items[endposition.st.ref_index]).endpos.y,
										'(P3)', True);
              reihe_endp: z_marke(DC, fparent, referenz, True, pvektor_reihe(ausgabefenster.liste.items[endposition.st.ref_index]).reihe_endpos.x,
                  pvektor_reihe(ausgabefenster.liste.items[endposition.st.ref_index]).reihe_endpos.y, '(P2)', True);
            end;
          temp_markiert := endmarkiert^;
          endmarkiert^ := True;
          zeichne_nullpunkt(dc, nur_E);
          endmarkiert^ := temp_markiert;
          alt_graphx := ausgabefenster.Bezug_graphx;
          alt_graphy := ausgabefenster.Bezug_graphy;
          ausgabefenster.bezug_graphx := -1;
					ausgabefenster.bezug_graphy := -1;
					if frP2.rabsolutxin.Checked and (frp2.cabsolutx.text <> cversatz) then
					begin
						ausgabefenster.bezug_graphx := getelementgraphbalkennr(frP2.cAbsolutXIn.ItemIndex);
						pelement(ausgabefenster.liste.items[ausgabefenster.bezug_graphx]).zeichne_marken(dc);
					end
					else ausgabefenster.bezug_graphx := -1;
					if frP2.rabsolutyin.Checked and (frp2.cabsoluty.text <> cversatz) then
					begin
						ausgabefenster.bezug_graphy := getelementgraphbalkennr(frP2.cAbsolutyIn.ItemIndex);
						pelement(ausgabefenster.liste.items[ausgabefenster.bezug_graphy]).zeichne_marken(dc);
					end
					else ausgabefenster.bezug_graphy := -1;
					ausgabefenster.Bezug_graphx := alt_graphx;
					ausgabefenster.Bezug_graphy := alt_graphy;
				end;
			end
			else if element.typ <> ed_vektor_reihe then z_marke(DC, fparent, e_s^.st.typ, False, endpos.x, endpos.y, 'P2', True)
			else z_marke(DC, fparent, pvektor_reihe(element).es_s^.st.typ, False, pvektor_reihe(element).reihe_endpos.x, pvektor_reihe(element).reihe_endpos.y, 'P2', True);
		if typ = ed_vektor_reihe then with pvektor_reihe(element)^ do
			begin
				if pceigenschaften.ActivePage = tsRVP3 then z_marke(DC, fparent, e_s^.st.typ, True, endpos.x, endpos.y, 'P3', True)
				else z_marke(DC, fparent, e_s^.st.typ, False, endpos.x, endpos.y, 'P3', True);
			end;
		if typ = ed_pfeil then with element^ do
			begin
				if pceigenschaften.ActivePage = tsbreitpfeil then z_marke(DC, fparent, e_s^.st.typ, True, endpos.x, endpos.y, 'P2', True)
				else z_marke(DC, fparent, e_s^.st.typ, False, endpos.x, endpos.y, 'P2', True);
			end;
		if typ = ed_skala then
		begin
			if (pcEigenschaften.ActivePage = tsSkala) and bSkalaElementnamenZeigen.Down then for pz := 0 to ausgabefenster.liste^.Count - 1 do pelement(ausgabefenster.liste^.items[pz]).zeichne_elementname(dc);
		end;
	end;
end;

procedure Teigenschaftenform.pceigenschaftenChange(Sender: TObject);
begin
  zeichne_element;
end;

procedure Teigenschaftenform.frP1bfixiertClick(Sender: TObject);
begin
	frP1.bfixiertClick(Sender);
	pceigenschaften.Width := 116 + frP1.xfixiert.Width;
	clientwidth := pceigenschaften.Width + 16;
	if not nicht_update then with element^ do
		begin
			s_s.st.typ := fixiert;
			s_s.st.xskaltyp := nicht;
			s_s.st.yskaltyp := nicht;
			s_s.st.zeiger_auf_x := NIL;
			s_s.st.zeiger_auf_y := NIL;
			s_s.st.null_noch_setzen := True;
			zeichne_element;
		end;
	frp1.cFixiertBildhintergrund.visible := ((element.typ in [ed_bitmap, ed_text, ed_benutzer_bitmap]) or (element.e_s.st.typ = fixiert)) and
		not (element.Typ in [ed_vektor, ed_pfeil, ed_pfeilNeu, ed_vektor_reihe, ed_uhr, ed_skala, ed_video]);
	frp1.lFixiertBildhintergrund.visible := ((element.typ in [ed_bitmap, ed_text, ed_benutzer_bitmap]) or (element.e_s.st.typ = fixiert)) and
		not (element.Typ in [ed_vektor, ed_pfeil, ed_pfeilNeu, ed_vektor_reihe, ed_uhr, ed_skala, ed_video]);
	frp1.cFixiertBildhintergrund.Checked := element.in_hintergrund_zeichnen;
	p1xOK := True;
	p1yOK := True;
	eNameChange(Self);
end;

procedure Teigenschaftenform.frP1bkonstanteformClick(Sender: TObject);
begin
	frP1.bkonstanteformClick(Sender);
	pceigenschaften.Width := 116 + frP1.xkonstanteform.Width;
	clientwidth := pceigenschaften.Width + 16;
	if not nicht_update then with element^ do
		begin
			s_s.st.typ := mitbewegen;
			s_s.st.xskaltyp := nicht;
			s_s.st.yskaltyp := nicht;
			s_s.st.zeiger_auf_x := NIL;
			s_s.st.zeiger_auf_y := NIL;
			s_s.st.null_noch_setzen := True;
			zeichne_element;
		end;
	element.in_hintergrund_zeichnen := False;
	p1xOK := True;
	p1yOK := True;
	eNameChange(Self);
end;

procedure Teigenschaftenform.frP2bfixiertClick(Sender: TObject);
begin
  frP2.bfixiertClick(Sender);
  pceigenschaften.Width := 116 + frP1.xfixiert.Width;
  clientwidth := pceigenschaften.Width + 16;
  if not nicht_update then with element^ do
    begin
      endposition.st.typ := fixiert;
      endposition.st.xskaltyp := nicht;
      endposition.st.yskaltyp := nicht;
      endposition.st.null_noch_setzen := True;
      endposition.st.zeiger_auf_x := NIL;
      endposition.st.zeiger_auf_y := NIL;
			zeichne_element;
    end;
	frp2.cFixiertBildhintergrund.visible := ((element.typ in [ed_bitmap, ed_text, ed_benutzer_bitmap]) or (element.s_s.st.typ = fixiert)) and
		not (element.Typ in [ed_vektor, ed_pfeil, ed_pfeilNeu, ed_vektor_reihe, ed_uhr, ed_skala, ed_video]);
	frp2.lFixiertBildhintergrund.visible := ((element.typ in [ed_bitmap, ed_text, ed_benutzer_bitmap]) or (element.s_s.st.typ = fixiert)) and
		not (element.Typ in [ed_vektor, ed_pfeil, ed_pfeilNeu, ed_vektor_reihe, ed_uhr, ed_skala, ed_video]);
	frp2.cFixiertBildhintergrund.Checked := element.in_hintergrund_zeichnen;
end;

procedure Teigenschaftenform.frP2bkonstanteformClick(Sender: TObject);
begin
  frP2.bkonstanteformClick(Sender);
  pceigenschaften.Width := 116 + frP1.xkonstanteform.Width;
	clientwidth := pceigenschaften.Width + 16;
  if not nicht_update then with element^ do
    begin
      endposition.st.typ := mitbewegen;
      endposition.st.xskaltyp := nicht;
      endposition.st.yskaltyp := nicht;
      endposition.st.zeiger_auf_x := NIL;
      endposition.st.zeiger_auf_y := NIL;
      endposition.st.null_noch_setzen := True;
      zeichne_element;
    end;
  element.in_hintergrund_zeichnen := False;
end;

procedure Teigenschaftenform.frP1bnachlaeuferClick(Sender: TObject);
var 
  alt_nicht_update: Boolean;
  zaehler: Integer;
begin
	frP1.bNachlaeuferElementnamenZeigen.down := False;
	frP1.bnachlaeuferClick(Sender);
  pceigenschaften.Width := 116 + frP1.xnachlaeufer.Width;
  clientwidth := pceigenschaften.Width + 16;
  if not nicht_update then with element^ do
    begin
      if s_s.st.typ <> referenz then if ausgabefenster.bezug_index = -1 then
        begin
          zaehler := -1;
          repeat
            inc(zaehler);
					until (zaehler = ausgabefenster.liste.Count) or (pelement(ausgabefenster.liste.items[zaehler]).typ < ed_ausgabe);
					if zaehler = ausgabefenster.liste.Count then zaehler := 0;
          s_s.st.ref_index := zaehler;
          s_s.st.ref_punkt := startp;
        end
        else
        begin
          s_s.st.ref_index := ausgabefenster.bezug_index;
          s_s.st.ref_punkt := ausgabefenster.bezug_punkt;
        end;
      s_s.st.typ := referenz;
      s_s.st.xskaltyp := nicht;
      s_s.st.yskaltyp := nicht;
      s_s.st.zeiger_auf_x := NIL;
      s_s.st.zeiger_auf_y := NIL;
      s_s.st.null_noch_setzen := True;
    end;
	alt_nicht_update := nicht_update;
	nicht_update := True;
	frP1.cNachlaeuferElement.ItemIndex := getelementindex(element.s_s.st.ref_index);
	frP1cNachlaeuferElementChange(self);
	case element.s_s.st.ref_punkt of
		startp: frP1.cNachlaeuferPunkt.ItemIndex := 0;
		endp: if pelement(ausgabefenster.liste.at(element.s_s.st.ref_index)).typ <> ed_vektor_reihe then frP1.cNachlaeuferPunkt.ItemIndex := 1
			else frP1.cNachlaeuferPunkt.ItemIndex := 2;
		reihe_endp: frP1.cNachlaeuferPunkt.ItemIndex := 1;
	end;
	verbindung_bezug_punkt := element.s_s.st.ref_punkt;
	verbindung_bezug_index := element.s_s.st.ref_index;
	element.in_hintergrund_zeichnen := False;
	nicht_update := alt_nicht_update;
	if not nicht_update then zeichne_element;
	p1xOK := True;
	p1yOK := True;
	eNameChange(Self);
end;

procedure Teigenschaftenform.frP2bnachlaeuferClick(Sender: TObject);
var 
  alt_nicht_update: Boolean;
  zaehler: Integer;
begin
  frP2.bNachlaeuferElementnamenZeigen.down := False;
  frP2.bnachlaeuferClick(Sender);
  pceigenschaften.Width := 116 + frP1.xnachlaeufer.Width;
  clientwidth := pceigenschaften.Width + 16;
	if not nicht_update then with element^ do
    begin
      if endposition.st.typ <> referenz then if ausgabefenster.bezug_index = -1 then
        begin
          zaehler := -1;
          repeat
            inc(zaehler);
          until (zaehler = ausgabefenster.liste.Count) or (pelement(ausgabefenster.liste.items[zaehler]).typ < ed_ausgabe);
          if zaehler = ausgabefenster.liste.Count then zaehler := 0;
          endposition.st.ref_index := zaehler;
          endposition.st.ref_punkt := startp;
        end
        else
        begin
          endposition.st.ref_index := ausgabefenster.bezug_index;
          endposition.st.ref_punkt := ausgabefenster.bezug_punkt;
        end;
			endposition.st.typ := referenz;
      endposition.st.xskaltyp := nicht;
      endposition.st.yskaltyp := nicht;
      endposition.st.zeiger_auf_x := NIL;
      endposition.st.zeiger_auf_y := NIL;
      endposition.st.null_noch_setzen := True;
    end;
  alt_nicht_update := nicht_update;
  nicht_update := True;
  frP2.cNachlaeuferElement.ItemIndex := getelementindex(endposition.st.ref_index);
  frP2cNachlaeuferElementChange(self);
  case endposition.st.ref_punkt of
    startp: frP2.cNachlaeuferPunkt.ItemIndex := 0;
    endp: if pelement(ausgabefenster.liste.at(endposition.st.ref_index)).typ <> ed_vektor_reihe then frP2.cNachlaeuferPunkt.ItemIndex := 1
      else frP2.cNachlaeuferPunkt.ItemIndex := 2;
    reihe_endp: frP2.cNachlaeuferPunkt.ItemIndex := 1;
  end;
  verbindung_bezug_punkt := endposition.st.ref_punkt;
  verbindung_bezug_index := endposition.st.ref_index;
  element.in_hintergrund_zeichnen := False;
  nicht_update := alt_nicht_update;
  if not nicht_update then zeichne_element;
end;

procedure Teigenschaftenform.frP2cNachlaeuferElementChange(Sender: TObject);
var 
	alt_nicht_update: Boolean;
begin
  alt_nicht_update := nicht_update;
  nicht_update := True;
  verbindung_bezug_index := getelementnr(frP2.cnachlaeuferelement.ItemIndex);
	frP2.cNachlaeuferPunkt.Clear;
  frP2.cNachlaeuferPunkt.items.add('P1');
  case pelement(ausgabefenster.liste.items[verbindung_bezug_index]).typ of
    ed_zlinie, ed_zrechteck, ed_dreieck, ed_vektor, ed_feder, ed_widerstandkette, ed_kreis, ed_pfeil, ed_pfeilNeu, ed_uhr, ed_skala: frP2.cNachlaeuferPunkt.items.add('P2');
    ed_vektor_reihe:
    begin
      frP2.cNachlaeuferPunkt.items.add('P2');
      frP2.cNachlaeuferPunkt.items.add('P3');
    end;
  end;
  frP2.cNachlaeuferPunkt.ItemIndex := 0;
  nicht_update := alt_nicht_update;
  frP2cNachlaeuferPunktchange(self);
  frP2.cNachlaeuferPunkt.visible := frP2.cNachlaeuferPunkt.items.Count > 0;
  if not nicht_update then
  begin
    endposition.st.ref_index := verbindung_bezug_index;
    zeichne_element;
  end;
end;

procedure Teigenschaftenform.frP1cNachlaeuferElementChange(Sender: TObject);
var 
  alt_nicht_update: Boolean;
begin
	alt_nicht_update := nicht_update;
  nicht_update := True;
  verbindung_bezug_index := getelementnr(frP1.cnachlaeuferelement.ItemIndex);
  frP1.cNachlaeuferPunkt.Clear;
  frP1.cNachlaeuferPunkt.items.add('P1');
  case pelement(ausgabefenster.liste.items[verbindung_bezug_index]).typ of
		ed_zlinie, ed_zrechteck, ed_dreieck, ed_vektor, ed_feder, ed_widerstandkette, ed_kreis, ed_pfeil, ed_pfeilNeu, ed_uhr, ed_skala: frP1.cNachlaeuferPunkt.items.add('P2');
    ed_vektor_reihe:
    begin
      frP1.cNachlaeuferPunkt.items.add('P2');
      frP1.cNachlaeuferPunkt.items.add('P3');
    end;
  end;
	frP1.cNachlaeuferPunkt.ItemIndex := 0;
  nicht_update := alt_nicht_update;
  frP1cNachlaeuferPunktchange(self);
  frP1.cNachlaeuferPunkt.visible := frP1.cNachlaeuferPunkt.items.Count > 0;
  if not nicht_update then
  begin
    element.s_s.st.ref_index := verbindung_bezug_index;
    zeichne_element;
  end;
end;

procedure Teigenschaftenform.frP1cNachlaeuferPunktChange(Sender: TObject);
begin
  if not nicht_update then with element^ do
    begin
      case frP1.cNachlaeuferPunkt.ItemIndex of
        0: verbindung_bezug_punkt := startp;
        1: if pelement(ausgabefenster.liste.at(element.s_s.st.ref_index)).typ <> ed_vektor_reihe then verbindung_bezug_punkt := endp 
          else verbindung_bezug_punkt := reihe_endp;
        2: verbindung_bezug_punkt := endp;
      end;
      s_s.st.ref_punkt := verbindung_bezug_punkt;
      zeichne_element;
    end;
end;

function Teigenschaftenform.getelementnr(index: Longint): Longint;
var 
  zaehler, elementnr: Longint;
begin
  zaehler := -1;
  elementnr := -1;
  repeat
    inc(elementnr);
    if pelement(ausgabefenster.liste.items[elementnr]).typ in [ed_zlinie..ed_benutzer_bitmap] then inc(zaehler);
  until zaehler = index;
  getelementnr := elementnr;
end;

function Teigenschaftenform.getelementgraphnr(index: Longint): Longint;
var 
  zaehler, elementnr: Longint;
begin
	zaehler := -1;
  elementnr := -1;
  repeat
    inc(elementnr);
    if pelement(ausgabefenster.liste.items[elementnr]).typ in [ed_zlinie..ed_benutzer_bitmap, ed_graph] then inc(zaehler);
  until zaehler = index;
  getelementgraphnr := elementnr;
end;

function Teigenschaftenform.getelementgraphbalkennr(index: Longint): Longint;
var 
  zaehler, elementnr: Longint;
begin
  zaehler := -1;
  elementnr := -1;
  repeat
    inc(elementnr);
    if pelement(ausgabefenster.liste.items[elementnr]).typ in [ed_graph, ed_balken] then inc(zaehler);
  until zaehler = index;
  getelementgraphbalkennr := elementnr;
end;

function Teigenschaftenform.getelementindex(nr: Longint): Longint;
var 
  zaehler, elementnr: Longint;
begin
  if nr = -1 then getelementindex := 0
  else
  begin
    zaehler := -1;
    elementnr := -1;
    repeat
      inc(elementnr);
      if pelement(ausgabefenster.liste.items[elementnr]).typ in [ed_zlinie..ed_benutzer_bitmap] then inc(zaehler);
    until (elementnr = nr) or (elementnr = ausgabefenster.liste.Count - 1);
    getelementindex := zaehler;
  end;
end;

function Teigenschaftenform.getelementgraphindex(nr: Longint): Longint;
var 
  zaehler, elementnr: Longint;
begin
	if nr = -1 then getelementgraphindex := 0
  else
  begin
    zaehler := -1;
    elementnr := -1;
    repeat
      inc(elementnr);
      if pelement(ausgabefenster.liste.items[elementnr]).typ in [ed_zlinie..ed_benutzer_bitmap, ed_graph] then inc(zaehler);
    until (elementnr = nr) or (elementnr = ausgabefenster.liste.Count - 1);
    getelementgraphindex := zaehler;
  end;
end;

function Teigenschaftenform.getelementgraphbalkenindex(nr: Longint): Longint;
var 
  zaehler, elementnr: Longint;
begin
  if nr = -1 then getelementgraphbalkenindex := 0
  else
  begin
    zaehler := -1;
    elementnr := -1;
    repeat
      inc(elementnr);
      if pelement(ausgabefenster.liste.items[elementnr]).typ in [ed_graph, ed_balken] then inc(zaehler);
    until (elementnr = nr) or (elementnr = ausgabefenster.liste.Count - 1);
    getelementgraphbalkenindex := zaehler;
  end;
end;

procedure Teigenschaftenform.frP2cNachlaeuferPunktChange(Sender: TObject);
begin
  if not nicht_update then with element^ do
    begin
      case frP2.cNachlaeuferPunkt.ItemIndex of
        0: verbindung_bezug_punkt := startp;
        1: if pelement(ausgabefenster.liste.at(endposition.st.ref_index)).typ <> ed_vektor_reihe then verbindung_bezug_punkt := endp 
          else verbindung_bezug_punkt := reihe_endp;
        2: verbindung_bezug_punkt := endp;
      end;
      endposition.st.ref_punkt := verbindung_bezug_punkt;
      zeichne_element;
    end;
end;

procedure Teigenschaftenform.frP1bNachlaeuferElementnamenZeigenClick(Sender: TObject);
begin
  zeichne_element;
end;

procedure Teigenschaftenform.tsp2Show(Sender: TObject);
begin
	case endposition.st.typ of
		fixiert: pceigenschaften.Width := 116 + frP2.xfixiert.Width;
		mitbewegen: pceigenschaften.Width := 116 + frP2.xkonstanteform.Width;
		relativ: pceigenschaften.Width := 116 + frP2.xrelativ.Width;
		absolut: pceigenschaften.Width := 116 + frP2.xabsolut.Width;
		referenz: pceigenschaften.Width := 116 + frP2.xnachlaeufer.Width;
	end;
	clientwidth := pceigenschaften.Width + 16;
  pceigenschaften.Height := 258;
	clientheight := pceigenschaften.Height + 76;
	frP2.bNachlaeuferElementnamenZeigen.down := False;
	frp2.cFixiertBildhintergrund.visible := ((element.typ in [ed_bitmap, ed_text, ed_benutzer_bitmap]) or (element.s_s.st.typ = fixiert)) and
		not (element.Typ in [ed_vektor, ed_pfeil, ed_pfeilNeu, ed_vektor_reihe, ed_uhr, ed_skala, ed_video]);
	frp2.lFixiertBildhintergrund.visible := ((element.typ in [ed_bitmap, ed_text, ed_benutzer_bitmap]) or (element.s_s.st.typ = fixiert)) and
		not (element.Typ in [ed_vektor, ed_pfeil, ed_pfeilNeu, ed_vektor_reihe, ed_uhr, ed_skala, ed_video]);
	frp2.cFixiertBildhintergrund.Checked := element.in_hintergrund_zeichnen;
end;

procedure Teigenschaftenform.frP1brelativClick(Sender: TObject);
var 
  alt_nicht_update: Boolean;
begin
  frp1.crelativdxchange(Sender);
  frP1.brelativClick(Sender);
  pceigenschaften.Width := 116 + frP1.xrelativ.Width;
  clientwidth := pceigenschaften.Width + 16;
  if not nicht_update then with element^ do
    begin
      if s_s.st.typ <> relativ then
      begin
        s_s.st.xbez := '[ 0 ]';
        s_s.st.ybez := '[ 0 ]';
        s_s.st.f_x := 1;
        s_s.st.f_y := 1;
				s_s.st.ref_index := ausgabefenster.bezug_index;
        s_s.st.ref_punkt := ausgabefenster.bezug_punkt;
        s_s.st.xskaltyp := nicht;
        s_s.st.yskaltyp := nicht;
        s_s.st.zeiger_auf_x := NIL;
        s_s.st.zeiger_auf_y := NIL;
        s_s.st.null_noch_setzen := True;
      end;
      s_s.st.typ := relativ;
		end;
  alt_nicht_update := nicht_update;
  nicht_update := True;
  with element^ do
	begin
		if getitemnr(frP1.crelativdx, getonlyvarname(s_s.st.xbez)) > 0 then frP1.crelativdx.Text := GetOnlyVarArray(s_s.st.xbez)
		else frP1.crelativdx.Text := '[ 0 ]';
    if getitemnr(frP1.crelativdy, getonlyvarname(s_s.st.ybez)) > 0 then frP1.crelativdy.Text := GetOnlyVarArray(s_s.st.ybez)
    else frP1.crelativdy.Text := '[ 0 ]';
    frP1.erelativfaktordx.Text := strr(s_s.st.f_x, 3);
    frP1.erelativfaktordy.Text := strr(s_s.st.f_y, 3);
  end;
  element.in_hintergrund_zeichnen := False;
  nicht_update := alt_nicht_update;
  if not nicht_update then zeichne_element;
end;

procedure Teigenschaftenform.frP1babsolutClick(Sender: TObject);
var
  alt_nicht_update: Boolean;
begin
	frp1.cabsolutalternativeskalierungx.Checked := True;
	frp1.cabsolutalternativeskalierungy.Checked := True;	 
	frp1.cabsolutxchange(Sender);
	frP1.babsolutElementnamenZeigen.down := False;
	frP1.babsolutClick(Sender);
	pceigenschaften.Width := 116 + frP1.xabsolut.Width;
	clientwidth := pceigenschaften.Width + 16;
	if not nicht_update then with element^ do
		begin
			if s_s.st.typ <> absolut then
			begin
				s_s.st.xbez := '[ konstant ]';
				s_s.st.ybez := '[ konstant ]';
				s_s.st.f_x := 1;
				s_s.st.f_y := 1;
				s_s.st.xskaltyp := bereich;
				s_s.st.xskal := '*';
				s_s.st.xgraphbez_x := '*';
				s_s.st.xFenster := ausgabefenster.Bezug_graphx;
				s_s.st.yskaltyp := bereich;
				s_s.st.yskal := '*';
				s_s.st.ygraphbez_x := '*';
				s_s.st.yFenster := ausgabefenster.Bezug_graphy;
				s_s.st.ref_index := -1;
				s_s.st.ref_punkt := startp;
				s_s.st.zeiger_auf_x := NIL;
				s_s.st.zeiger_auf_y := NIL;
				s_s.st.null_noch_setzen := True;
				s_s.st.ref_pol := False;
			end;
			s_s.st.typ := absolut;
		end;
	alt_nicht_update := nicht_update;
	nicht_update := True;
	with element^ do
	begin
		frP1.rKartesisch.Checked := not s_s.st.ref_pol;
		frP1.rPolar.Checked := s_s.st.ref_pol;
		frP1.eAbsolutPhiNull.Value := s_s.PhiNull;
		if getitemnr(frP1.cabsolutx, getonlyvarname(s_s.st.xbez)) > 0 then frP1.cabsolutx.Text := GetOnlyVarArray(s_s.st.xbez)
		else frP1.cabsolutx.ItemIndex := 0;
		if getitemnr(frP1.cabsoluty, getonlyvarname(s_s.st.ybez)) > 0 then frP1.cabsoluty.Text := GetOnlyVarArray(s_s.st.ybez)
		else frP1.cabsoluty.ItemIndex := 0;
		frP1.eabsolutfaktorx.Text := strr(s_s.st.f_x, 3);
		frP1.eabsolutfaktory.Text := strr(s_s.st.f_y, 3);
		selectitem(frP1.cabsolutxwie, getonlyvarname(s_s.st.xskal));
		selectitem(frP1.cabsolutywie, getonlyvarname(s_s.st.yskal));
		frP1.cabsolutxin.ItemIndex := maximum(0,getelementgraphbalkenindex(s_s.st.xfenster));
		frP1.cabsolutyin.ItemIndex := maximum(0,getelementgraphbalkenindex(s_s.st.yfenster));
		frP1cabsolutxinchange(self);
		frP1cabsolutyinchange(self);
		selectitem(frP1.cabsolutxgraph, s_s.st.xgraphbez_x + ' -> ' + s_s.st.xgraphbez_y);
		selectitem(frP1.cabsolutygraph, s_s.st.ygraphbez_x + ' -> ' + s_s.st.ygraphbez_y);
		case s_s.st.xskaltyp of
			nicht, bereich: frP1.rabsolutxbereich.Checked := True;
			graph, balken: frP1.rabsolutxin.Checked := True;
			wiey: frP1.rabsolutxwiey.Checked := True;
		end;
		case s_s.st.yskaltyp of
			nicht, bereich: frP1.rabsolutybereich.Checked := True;
			graph, balken: frP1.rabsolutyin.Checked := True;
			wiex: frP1.rabsolutywiex.Checked := True;
		end;
		frP1.babsolutabsnullpunktsetzen.down := not s_s.st.null_noch_setzen and (s_s.st.ref_index = -1);
		if (s_s.st.ref_index <> -1) then
		begin
			frP1.babsolutrelnullpunkt.down := not s_s.st.null_noch_setzen;
			frP1.babsolutrelnullpunktclick(self);
			frP1.cabsolutrelnullpunkt.ItemIndex := getelementgraphindex(s_s.st.ref_index);
			verbindung_bezug_punkt := s_s.st.ref_punkt;
			verbindung_bezug_index := s_s.st.ref_index;
			frP1cabsolutrelnullpunktchange(self);
			if pelement(ausgabefenster.liste.items[element.s_s.st.ref_index]).typ = ed_graph then frP1.cabsolutrelnullpunktPunkt.ItemIndex := maximum(0,Integer(s_s.st.ref_punkt) - 1)
			else case s_s.st.ref_punkt of
					startp: frP1.cabsolutrelnullpunktPunkt.ItemIndex := 0;
					endp: if pelement(ausgabefenster.liste.at(element.s_s.st.ref_index)).typ <> ed_vektor_reihe then frP1.cabsolutrelnullpunktPunkt.ItemIndex := 1
						else frP1.cabsolutrelnullpunktPunkt.ItemIndex := 2;
					reihe_endp: frP1.cabsolutrelnullpunktPunkt.ItemIndex := 1;
				end;
		end
		else
		begin
			frP1.babsolutrelnullpunkt.down := False;
			frP1.babsolutrelnullpunktclick(self);
			frP1.babsolutabsnullpunktsetzen.down := not s_s.st.null_noch_setzen;
			frP1.cabsolutrelnullpunkt.ItemIndex := 0;
			frP1cabsolutrelnullpunktchange(self);
		end;
		if not s_s.st.null_noch_setzen then
		begin
			CheckVersatz(frp1.cabsolutx);
			CheckVersatz(frp1.cabsoluty);
		end
		else
		begin
			CheckFest(frp1.cabsolutx);
			CheckFest(frp1.cabsoluty);
		end;
		frp1.cabsolutxchange(Sender);
		if getitemnr(frP1.cabsolutx, getonlyvarname(s_s.st.xbez)) > 0 then frP1.cabsolutx.Text := GetOnlyVarArray(s_s.st.xbez)
		else frP1.cabsolutx.ItemIndex := 0;
		if getitemnr(frP1.cabsoluty, getonlyvarname(s_s.st.ybez)) > 0 then frP1.cabsoluty.Text := GetOnlyVarArray(s_s.st.ybez)
		else frP1.cabsoluty.ItemIndex := 0;

		frp1.cabsolutalternativeskalierungx.Checked := (frp1.cabsolutx.Text <> cfest) and (frp1.cabsolutx.Text <> cversatz) and (trim(getonlyvarname(frp1.cabsolutx.Text)) <> trim(getonlyvarname(frp1.cabsolutxwie.Text)));
		frp1.cabsolutxwie.Visible := frp1.cabsolutalternativeskalierungx.checked and frp1.cabsolutalternativeskalierungx.visible;
		frp1.cabsolutalternativeskalierungy.Checked := (frp1.cabsoluty.Text <> cfest) and (frp1.cabsoluty.Text <> cversatz) and (trim(getonlyvarname(frp1.cabsoluty.Text)) <> trim(getonlyvarname(frp1.cabsolutywie.Text)));
		frp1.cabsolutywie.Visible := frp1.cabsolutalternativeskalierungy.checked and frp1.cabsolutalternativeskalierungy.visible;
		frp1.cAbsolutXChange(Self);
	end;
	if frp1.cabsolutx.text = cversatz then
	begin
		frP1.eAbsolutFaktorX.Text := Strr(Element.Startpos.X - Element.s_s.st.Null.X, 3);
		element.s_s.st.f_x := valr(frP1.eabsolutfaktorx.Text);
	end;
	if frp1.cabsoluty.text = cversatz then
	begin
		frP1.eAbsolutFaktorY.Text := Strr(Element.Startpos.Y - Element.s_s.st.Null.Y, 3);
		element.s_s.st.f_y := valr(frP1.eabsolutfaktory.Text);
	end;
	element.in_hintergrund_zeichnen := False;
	nicht_update := alt_nicht_update;
	if not nicht_update then zeichne_element;
	frp1.bAbsolutNullpunktLoeschen.visible := frP1.bAbsolutAbsNullpunktSetzen.Down or frp1.bAbsolutRelNullpunkt.down;
end;

procedure Teigenschaftenform.frP2brelativClick(Sender: TObject);
var
  alt_nicht_update: Boolean;
begin
  frp2.crelativdxchange(Sender);
  frP2.brelativClick(Sender);
  pceigenschaften.Width := 116 + frP2.xrelativ.Width;
  clientwidth := pceigenschaften.Width + 16;
	if not nicht_update then with element^ do
    begin
			if endposition.st.typ <> relativ then
      begin
        endposition.st.xbez := '[ 0 ]';
        endposition.st.ybez := '[ 0 ]';
        endposition.st.f_x := 1;
        endposition.st.f_y := 1;
        endposition.st.xskaltyp := nicht;
        endposition.st.yskaltyp := nicht;
        endposition.st.zeiger_auf_x := NIL;
        endposition.st.zeiger_auf_y := NIL;
        endposition.st.null_noch_setzen := True;
      end;
      endposition.st.typ := relativ;
    end;
  alt_nicht_update := nicht_update;
  nicht_update := True;
  with element^ do
  begin
		if getitemnr(frP2.crelativdx, getonlyvarname(endposition.st.xbez)) > 0 then frP2.crelativdx.Text := GetOnlyVarArray(endposition.st.xbez)
		else frP2.crelativdx.Text := '[ 0 ]';
    if getitemnr(frP2.crelativdy, getonlyvarname(endposition.st.ybez)) > 0 then frP2.crelativdy.Text := GetOnlyVarArray(endposition.st.ybez)
    else frP2.crelativdy.Text := '[ 0 ]';
    frP2.erelativfaktordx.Text := strr(endposition.st.f_x, 3);
    frP2.erelativfaktordy.Text := strr(endposition.st.f_y, 3);
  end;
  element.in_hintergrund_zeichnen := False;
  nicht_update := alt_nicht_update;
  if not nicht_update then zeichne_element;
  frp1.bAbsolutNullpunktLoeschen.visible := frp1.bAbsolutAbsNullpunktSetzen.down or frp1.bAbsolutRelNullpunkt.down;
end;

procedure Teigenschaftenform.frP1cdxChange(Sender: TObject);
begin
  frp1.cRelativDxchange(Sender);
  if not nicht_update then with element^ do
    begin
			s_s.st.xbez := trim(frP1.crelativdx.Text);
      s_s.st.ybez := trim(frP1.crelativdy.Text);
      s_s.st.f_x := valr(frP1.erelativFaktorDx.Text);
      s_s.st.f_y := valr(frP1.erelativFaktorDy.Text);
    end;
end;

procedure Teigenschaftenform.frP2cdxChange(Sender: TObject);
begin
  frp2.cRelativDxchange(Sender);
  if not nicht_update then with element^ do
    begin
      endposition.st.xbez := trim(frP2.crelativdx.Text);
      endposition.st.ybez := trim(frP2.crelativdy.Text);
      endposition.st.f_x := valr(frP2.erelativFaktorDx.Text);
      endposition.st.f_y := valr(frP2.erelativFaktorDy.Text);
    end;
end;

procedure Teigenschaftenform.frP2eFaktorDxKeyPress(Sender: TObject;
  var Key: Char);
begin
  frP2.erelativFaktorDxKeyPress(Sender, Key);
end;

procedure Teigenschaftenform.frP2eFaktorDyKeyPress(Sender: TObject;
  var Key: Char);
begin
  frP2.erelativFaktorDxKeyPress(Sender, Key);
end;

procedure Teigenschaftenform.frP1eFaktorDxKeyPress(Sender: TObject;
  var Key: Char);
begin
  frP1.erelativFaktorDxKeyPress(Sender, Key);
end;

procedure Teigenschaftenform.frP1eFaktorDyKeyPress(Sender: TObject;
  var Key: Char);
begin
  frP1.erelativFaktorDxKeyPress(Sender, Key);
end;

procedure Teigenschaftenform.frP2babsolutClick(Sender: TObject);
var
	alt_nicht_update: Boolean;
begin
	frp2.cabsolutalternativeskalierungx.Checked := True;
	frp2.cabsolutalternativeskalierungy.Checked := True;
	frp2.cabsolutxchange(Sender);
	frP2.babsolutElementnamenZeigen.down := False;
	frP2.babsolutClick(Sender);
	frP2.xabsolut.Caption := {$ifdef usa} 'Link: absolute '{$else}' Verbindung: absolut '{$endif};
	pceigenschaften.Width := 116 + frP2.xabsolut.Width;
	clientwidth := pceigenschaften.Width + 16;
	if not nicht_update then with element^ do
		begin
			if endposition.st.typ <> absolut then
			begin
				endposition.st.xbez := '[ konstant ]';
				endposition.st.ybez := '[ konstant ]';
				endposition.st.f_x := 1;
				endposition.st.f_y := 1;
				endposition.st.xskaltyp := bereich;
				endposition.st.xskal := '*';
				endposition.st.xgraphbez_x := '*';
				endposition.st.xFenster := ausgabefenster.Bezug_graphx;
				endposition.st.yskaltyp := bereich;
				endposition.st.yskal := '*';
				endposition.st.ygraphbez_x := '*';
				endposition.st.yFenster := ausgabefenster.Bezug_graphy;
				endposition.st.ref_index := -1;
				endposition.st.ref_punkt := startp;
				endposition.st.zeiger_auf_x := NIL;
				endposition.st.zeiger_auf_y := NIL;
				endposition.st.null_noch_setzen := True;
				endposition.st.ref_pol := False;
			end;
			endposition.st.typ := absolut;
		end;
	alt_nicht_update := nicht_update;
	nicht_update := True;
	with element^ do
	begin
		frP2.rKartesisch.Checked := not endposition.st.ref_pol;
		frP2.rPolar.Checked := endposition.st.ref_pol;
		frP2.eAbsolutPhiNull.Value := endposition.PhiNull;
		if getitemnr(frP2.cabsolutx, getonlyvarname(endposition.st.xbez)) > 0 then frP2.cabsolutx.Text := GetOnlyVarArray(endposition.st.xbez)
		else frP2.cabsolutx.ItemIndex := 0;
		if getitemnr(frP2.cabsoluty, getonlyvarname(endposition.st.ybez)) > 0 then frP2.cabsoluty.Text := GetOnlyVarArray(endposition.st.ybez)
		else frP2.cabsoluty.ItemIndex := 0;
		frP2.eabsolutfaktorx.Text := strr(endposition.st.f_x, 3);
		frP2.eabsolutfaktory.Text := strr(endposition.st.f_y, 3);
		selectitem(frP2.cabsolutxwie, getonlyvarname(endposition.st.xskal));
		selectitem(frP2.cabsolutywie, getonlyvarname(endposition.st.yskal));
		frP2.cabsolutxin.ItemIndex := maximum(0,getelementgraphbalkenindex(endposition.st.xfenster));
		frP2.cabsolutyin.ItemIndex := maximum(0,getelementgraphbalkenindex(endposition.st.yfenster));
		frP2cabsolutxinchange(self);
		frP2cabsolutyinchange(self);
		selectitem(frP2.cabsolutxgraph, endposition.st.xgraphbez_x + ' -> ' + endposition.st.xgraphbez_y);
		selectitem(frP2.cabsolutygraph, endposition.st.ygraphbez_x + ' -> ' + endposition.st.ygraphbez_y);
		case endposition.st.xskaltyp of
			nicht, bereich: frP2.rabsolutxbereich.Checked := True;
			graph, balken: frP2.rabsolutxin.Checked := True;
			wiey: frP2.rabsolutxwiey.Checked := True;
		end;
		case endposition.st.yskaltyp of
			nicht, bereich: frP2.rabsolutybereich.Checked := True;
			graph, balken: frP2.rabsolutyin.Checked := True;
			wiex: frP2.rabsolutywiex.Checked := True;
		end;
		frP2.babsolutabsnullpunktsetzen.down := not endposition.st.null_noch_setzen and (endposition.st.ref_index = -1);
		if (endposition.st.ref_index <> -1) then
		begin
			frP2.babsolutrelnullpunkt.down := not endposition.st.null_noch_setzen;
			frP2.babsolutrelnullpunktclick(self);
			frP2.cabsolutrelnullpunkt.ItemIndex := getelementgraphindex(endposition.st.ref_index);
			verbindung_bezug_punkt := endposition.st.ref_punkt;
			verbindung_bezug_index := endposition.st.ref_index;
			frP2cabsolutrelnullpunktchange(self);
			if pelement(ausgabefenster.liste.items[endposition.st.ref_index]).typ = ed_graph then frP2.cabsolutrelnullpunktPunkt.ItemIndex := maximum(0,Integer(endposition.st.ref_punkt) - 1)
			else case endposition.st.ref_punkt of
					startp: frP2.cabsolutrelnullpunktPunkt.ItemIndex := 0;
					endp: if pelement(ausgabefenster.liste.at(endposition.st.ref_index)).typ <> ed_vektor_reihe then frP2.cabsolutrelnullpunktPunkt.ItemIndex := 1
						else frP2.cabsolutrelnullpunktPunkt.ItemIndex := 2;
					reihe_endp: frP2.cabsolutrelnullpunktPunkt.ItemIndex := 1;
				end;
		end
		else
		begin
			frP2.babsolutrelnullpunkt.down := False;
			frP2.babsolutrelnullpunktclick(self);
			frP2.babsolutabsnullpunktsetzen.down := not endposition.st.null_noch_setzen;
			frP2.cabsolutrelnullpunkt.ItemIndex := 0;
			frP2cabsolutrelnullpunktchange(self);
		end;
		if not endposition.st.null_noch_setzen then
		begin
			CheckVersatz(frp2.cabsolutx);
			CheckVersatz(frp2.cabsoluty);
		end
		else
		begin
			CheckFest(frp2.cabsolutx);
			CheckFest(frp2.cabsoluty);
		end;
		frp2.cabsolutxchange(Sender);
		if getitemnr(frP2.cabsolutx, getonlyvarname(endposition.st.xbez)) > 0 then frP2.cabsolutx.Text := GetOnlyVarArray(endposition.st.xbez)
		else frP2.cabsolutx.ItemIndex := 0;
		if getitemnr(frP2.cabsoluty, getonlyvarname(endposition.st.ybez)) > 0 then frP2.cabsoluty.Text := GetOnlyVarArray(endposition.st.ybez)
		else frP2.cabsoluty.ItemIndex := 0;

		frp2.cabsolutalternativeskalierungx.Checked := (frp2.cabsolutx.Text <> cfest) and (frp2.cabsolutx.Text <> cversatz) and (trim(getonlyvarname(frp2.cabsolutx.Text)) <> trim(getonlyvarname(frp2.cabsolutxwie.Text)));
		frp2.cabsolutxwie.Visible := frp2.cabsolutalternativeskalierungx.checked and frp2.cabsolutalternativeskalierungx.visible;
		frp2.cabsolutalternativeskalierungy.Checked := (frp2.cabsoluty.Text <> cfest) and (frp2.cabsoluty.Text <> cversatz) and (trim(getonlyvarname(frp2.cabsoluty.Text)) <> trim(getonlyvarname(frp2.cabsolutywie.Text)));
		frp2.cabsolutywie.Visible := frp2.cabsolutalternativeskalierungy.checked and frp2.cabsolutalternativeskalierungy.visible;
		frp2.cAbsolutXChange(Self);
	end;
	if frp2.cabsolutx.text = cversatz then
	begin
		if element.typ = ed_vektor_reihe then
			frP2.eAbsolutFaktorX.Text := Strr(PVektor_Reihe(Element).Reihe_Endpos.X - PVektor_Reihe(Element).es_s.st.Null.X, 3);
			frP2.eAbsolutFaktorX.Text := Strr(Element.Endpos.X - Element.e_s.st.Null.X, 3);
		endposition.st.f_x := valr(frp2.eabsolutfaktorx.Text);
	end;
	if frp2.cabsoluty.text = cversatz then
	begin
		if element.typ = ed_vektor_reihe then frP2.eAbsolutFaktorY.Text := Strr(PVektor_Reihe(Element).Reihe_Endpos.Y - PVektor_Reihe(Element).es_s.st.Null.Y, 3)
		else frP2.eAbsolutFaktorY.Text := Strr(Element.Endpos.Y - Element.e_s.st.Null.Y, 3);
		endposition.st.f_y := valr(frp2.eabsolutfaktory.Text);
	end;
	element.in_hintergrund_zeichnen := False;
	nicht_update := alt_nicht_update;
	if not nicht_update then zeichne_element;
	frp2.bAbsolutNullpunktLoeschen.visible := frp2.bAbsolutAbsNullpunktSetzen.down or frp2.bAbsolutRelNullpunkt.down;
end;

procedure Teigenschaftenform.FormHide(Sender: TObject);
begin
	ausgabefenster.updatemenu(False);
	if modalresult <> mrIgnore then
	begin
		element.s_markiert := alt_s_markiert;
		endmarkiert^ := alt_e_markiert;
		if element.typ = ed_vektor_reihe then pvektor_reihe(element).es_markiert := alt_es_markiert;
	end;
	element.s_nullpunkt.markiert := False;
	element.e_nullpunkt.markiert := False;

	if Element.Typ = ed_Video then
	begin
		bPlay.Down := False;
		bPlayClick(Self);
		PVideo(Element).VideoCounter := PVideo(Element).StartFrame;
		PVideo(Element).cVideo.Seek(PVideo(Element).StartFrame);
//!		fenster.nicht_paint := alt_nicht_paint;
//!		aendern_gr := alt_aendern_gr;
	end;
	zeichne_element;
end;

procedure Teigenschaftenform.tsReihenvektorShow(Sender: TObject);
begin
	pceigenschaften.Width := 353;
	clientwidth := pceigenschaften.Width + 16;
	pceigenschaften.Height := 353;
	clientheight := pceigenschaften.Height + 76;
	crvbreite.Text := stri(element.liniendicke);
	setfarbe_andere(crvfarbe, pvektor_reihe(element).l_farbe);
	zeichne_farbe_glyph(brvfarbe, pvektor_reihe(element).l_farbe);
	zeichne_farbe_glyph(brvresvektorfarbe, pvektor_reihe(element).res_vek_farbe);
	zeichne_farbe_glyph(brvssfarbe, pvektor_reihe(element).l_ss_farbe);
	zeichne_farbe_glyph(brvfffarbe, pvektor_reihe(element).l_ff_farbe);
end;

procedure Teigenschaftenform.frP1cAbsolutRelNullpunktChange(Sender: TObject);
var 
  alt_nicht_update, temp_s_markiert, temp_e_markiert: Boolean;
begin
	alt_nicht_update := nicht_update;
	nicht_update := True;
	verbindung_bezug_index := getelementgraphnr(frP1.cabsolutrelnullpunkt.ItemIndex);
	frP1.cabsolutrelnullpunktpunkt.Clear;
	case pelement(ausgabefenster.liste.items[verbindung_bezug_index]).typ of
		ed_text, ed_bitmap, ed_benutzer_bitmap, ed_video: frP1.cabsolutrelnullpunktpunkt.items.add('P1');
		ed_zlinie, ed_zrechteck, ed_dreieck, ed_vektor, ed_feder, ed_skala, ed_widerstandkette, ed_kreis, ed_pfeil, ed_pfeilNeu, ed_uhr:
		begin
			frP1.cabsolutrelnullpunktpunkt.items.add('P1');
			frP1.cabsolutrelnullpunktpunkt.items.add('P2');
		end;
		ed_vektor_reihe:
		begin
			frP1.cabsolutrelnullpunktpunkt.items.add('P1');
			frP1.cabsolutrelnullpunktpunkt.items.add('P2');
			frP1.cabsolutrelnullpunktpunkt.items.add('P3');
		end;
		ed_graph: frP1.cabsolutrelnullpunktpunkt.items.AddStrings(frP1.cAbsolutXGraph.items);
	end;
	frP1.cabsolutrelnullpunktpunkt.ItemIndex := 0;
	nicht_update := alt_nicht_update;
	frP1cabsolutrelnullpunktpunktchange(self);
	if pelement(ausgabefenster.liste.at(verbindung_bezug_index)).typ = ed_graph then verbindung_bezug_punkt := tverb_punkt(1)
	else verbindung_bezug_punkt := startp;
	frP1.cabsolutrelnullpunktpunkt.visible := (frP1.cabsolutrelnullpunktpunkt.items.Count > 0) and frP1.bAbsolutRelNullpunkt.down and frP1.babsolut.down;
	if not nicht_update and frP1.babsolutrelnullpunkt.down then with element^ do
		begin
			temp_e_markiert := endmarkiert^;
			temp_s_markiert := s_markiert;
			endmarkiert^ := False;
			s_markiert := True;
			setze_relativen_nullpunkt(verbindung_bezug_index, verbindung_bezug_punkt);
			endmarkiert^ := temp_e_markiert;
			s_markiert := temp_s_markiert;
			Element.Skalierung_festlegen;
			Element.AktualisiereSkalen(AusgabeFenster.Liste);
			zeichne_element;
		end;
end;

procedure Teigenschaftenform.frP1cAbsolutRelNullpunktPunktChange(Sender: TObject);
var
	temp_s_markiert, temp_e_markiert: Boolean;
begin
	if not nicht_update and frP1.babsolutrelnullpunkt.down then with element^ do
		begin
			if pelement(ausgabefenster.liste.at(element.s_s.st.ref_index)).typ = ed_graph then verbindung_bezug_punkt := tverb_punkt(maximum(1,frp1.cabsolutrelnullpunktpunkt.ItemIndex + 1))
			else case frP1.cabsolutrelnullpunktpunkt.ItemIndex of
					0: verbindung_bezug_punkt := startp;
					1: if pelement(ausgabefenster.liste.at(element.s_s.st.ref_index)).typ <> ed_vektor_reihe then verbindung_bezug_punkt := endp
						else verbindung_bezug_punkt := reihe_endp;
					2: verbindung_bezug_punkt := endp;
				end;
			temp_e_markiert := endmarkiert^;
			temp_s_markiert := s_markiert;
			endmarkiert^ := False;
			s_markiert := True;
			verbindung_bezug_index := getelementgraphnr(frP1.cabsolutrelnullpunkt.ItemIndex);
			setze_relativen_nullpunkt(verbindung_bezug_index, verbindung_bezug_punkt);
			nicht_update := true;
			if frP1.cAbsolutX.Text = cVersatz then frP1.eAbsolutFaktorX.Text := Strr(Startpos.X - s_s.st.Null.X, 3);
			if frP1.cAbsolutY.Text = cVersatz then frP1.eAbsolutFaktorY.Text := Strr(Startpos.Y - s_s.st.Null.Y, 3);
			nicht_update := false;			
			endmarkiert^ := temp_e_markiert;
			s_markiert := temp_s_markiert;
			Element.Skalierung_festlegen;
			Element.AktualisiereSkalen(AusgabeFenster.Liste);
			zeichne_element;
		end;
end;

procedure Teigenschaftenform.frP1bAbsolutElementnamenZeigenClick(Sender: TObject);
begin
	zeichne_element;
end;

procedure Teigenschaftenform.frP1bAbsolutAbsNullpunktSetzenClick(Sender: TObject);
begin
	frP1.bAbsolutAbsNullpunktSetzenClick(Sender);
	CheckVersatz(frp1.cabsolutx);
	CheckVersatz(frp1.cabsoluty);
	frp1.cabsolutxchange(Sender);
	frP1.cAbsolutRelNullpunkt.ItemIndex := 0;
	frP1.cAbsolutRelNullpunktPunkt.ItemIndex := 0;
	Ausgabefenster.Abs_Nullpunkt_Justieren := True;
	if element.s_s.st.null_noch_setzen or (element.s_s.st.ref_index <> -1) then Ausgabefenster.Abs_Nullpunkt := element.startpos
	else ausgabefenster.Abs_Nullpunkt := s2l(element.s_s.st.null);
	with element^ do
	begin
		s_s.st.null_noch_setzen := True;
		s_s.st.ref_index := -1;
		s_s.st.null.x := startpos.x;
		s_s.st.null.y := startpos.y;
		s_markiert := True;
	end;
	pakmaform.sperre_eingaben := seabsnullpunkt;
	modalresult := mrIgnore;
end;

procedure Teigenschaftenform.frP1bAbsolutRelNullpunktClick(Sender: TObject);
var
	alt_nicht_update, temp_s_markiert: Boolean;
begin
	if frP1.bAbsolutRelNullpunkt.down then
	begin
		frP1.bAbsolutRelNullpunktClick(Sender);
		CheckVersatz(frp1.cabsolutx);
		CheckVersatz(frp1.cabsoluty);
		frp1.cabsolutxchange(Sender);
		element.s_s.st.null_noch_setzen := False;
		element.s_s.st.ref_index := maximum(0,ausgabefenster.bezug_index);
		element.s_s.st.ref_punkt := ausgabefenster.bezug_punkt;
		alt_nicht_update := nicht_update;
		frP1.cabsolutrelnullpunkt.ItemIndex := maximum(0,getelementgraphindex(element.s_s.st.ref_index));
		nicht_update := alt_nicht_update;
		frP1cabsolutrelnullpunktchange(self);
		if pelement(ausgabefenster.liste.items[element.s_s.st.ref_index]).typ = ed_graph then frP1.cabsolutrelnullpunktPunkt.ItemIndex := maximum(0,Integer(element.s_s.st.ref_punkt) - 1)
		else case element.s_s.st.ref_punkt of
				startp: frP1.cabsolutrelnullpunktPunkt.ItemIndex := 0;
				endp: if pelement(ausgabefenster.liste.at(element.s_s.st.ref_index)).typ <> ed_vektor_reihe then frP1.cabsolutrelnullpunktPunkt.ItemIndex := 1
					else frP1.cabsolutrelnullpunktPunkt.ItemIndex := 2;
				reihe_endp: frP1.cabsolutrelnullpunktPunkt.ItemIndex := 1;
			end;
		temp_s_markiert := element.s_markiert;
		element.s_markiert := True;
		element.setze_relativen_nullpunkt(element.s_s.st.ref_index, element.s_s.st.ref_punkt);
		element.s_markiert := temp_s_markiert;
		Element.Skalierung_festlegen;
		Element.AktualisiereSkalen(AusgabeFenster.Liste);
		zeichne_element;
	end;
	frP1.bAbsolutRelNullpunkt.down := True;
	frp1.bAbsolutNullpunktLoeschen.visible := True;
end;

procedure Teigenschaftenform.frP1cAbsolutXInChange(Sender: TObject);
var
	alt_nicht_update: Boolean;
	Source: textfile;
  line, xvar, yvar: String;
begin
	if pelement(ausgabefenster.liste.items[getelementgraphbalkennr(frP1.cabsolutXIn.ItemIndex)]).typ = ed_graph then
	begin
		frP1.labsolutXGraph.visible := True;
		frP1.cabsolutXGraph.visible := True;
		alt_nicht_update := nicht_update;
		nicht_update := True;
		frP1.cAbsolutXGraph.Clear;
		assignfile(Source, graphdat_file);
		{$I-} reset(Source);{$I+}
		if ioresult = 0 then
		begin
			while not EOF(Source) do
			begin
				readln(Source, line);
				xvar := lowercase(trim(COPY(line, 1,entry)));
				yvar := lowercase(trim(COPY(line, entry + 1,entry)));
				frP1.cabsolutxgraph.items.Add(xvar + ' -> ' + yvar);
			end;
			closefile(Source);
		end;
		frP1.cabsolutxgraph.ItemIndex := 0;
		nicht_update := alt_nicht_update;
		frP1.labsolutXGraph.visible := True;
		frP1.cabsolutXGraph.visible := True;
//    frP1.cabsolutXGraph.visible := frP1.cabsolutXGraph.items.Count > 0;
		frP1cAbsolutXGraphChange(self);
	end
	else
	begin
		frP1.labsolutXGraph.visible := False;
		frP1.cabsolutXGraph.visible := False;
		frP1.cAbsolutXGraph.Clear;
		frp1.cAbsolutXGraph.Items.add(lowercase(trim(strpas(pbalken(ausgabefenster.liste.items[getelementgraphbalkennr(frP1.cabsolutXIn.ItemIndex)]).eigen.variable))));
		frp1.cAbsolutXGraph.itemindex := 0;
	end;
  frP1.cAbsolutXInChange(Sender);
	frP1cAbsolutXChange(self);
	if not nicht_update then zeichne_element;
end;

procedure Teigenschaftenform.frP1bAbsolutNullpunktLoeschenClick(Sender: TObject);
begin
	frP1.bAbsolutNullpunktLoeschenClick(Sender);
	CheckFest(frp1.cabsolutx);
	CheckFest(frp1.cabsoluty);
	frp1.cabsolutxchange(Sender);
	with element^ do
	begin
		s_s.st.null_noch_setzen := True;
		s_s.st.ref_index := -1;
		s_s.st.null.x := startpos.x;
		s_s.st.null.y := startpos.y;
	end;
	Element.Skalierung_festlegen;
	Element.AktualisiereSkalen(AusgabeFenster.Liste);
	frP1.cAbsolutRelNullpunkt.ItemIndex := 0;
	frP1.cAbsolutRelNullpunktPunkt.ItemIndex := 0;
	zeichne_element;
	frp1.bAbsolutNullpunktLoeschen.visible := False;
end;

procedure Teigenschaftenform.frP1cAbsolutXGraphChange(Sender: TObject);
begin
  frP1.cAbsolutXInChange(Sender);
  frP1cAbsolutXChange(self);
end;

procedure Teigenschaftenform.frP1cAbsolutYInChange(Sender: TObject);
var 
  alt_nicht_update: Boolean;
  Source: textfile;
  line, xvar, yvar: String;
begin
	if pelement(ausgabefenster.liste.items[getelementgraphbalkennr(frP1.cabsolutYIn.ItemIndex)]).typ = ed_graph then
	begin
		frP1.labsolutYGraph.visible := True;
		frP1.cabsolutYGraph.visible := True;
		alt_nicht_update := nicht_update;
		nicht_update := True;
		frP1.cAbsolutYGraph.Clear;
		assignfile(Source, graphdat_file);
		{$I-} reset(Source);{$I+}
		if ioresult = 0 then
		begin
			while not EOF(Source) do
			begin
				readln(Source, line);
				xvar := lowercase(trim(COPY(line, 1,entry)));
				yvar := lowercase(trim(COPY(line, entry + 1,entry)));
				frP1.cabsolutygraph.items.Add(xvar + ' -> ' + yvar);
			end;
			closefile(Source);
		end;
		frP1.cabsolutygraph.ItemIndex := 0;
		nicht_update := alt_nicht_update;
		frP1.labsolutYGraph.visible := True;
		frP1.cabsolutYGraph.visible := True;
//    frP1.cabsolutYGraph.visible := frP1.cabsolutYGraph.items.Count > 0;
		frP1cAbsolutYGraphChange(self);
	end
	else
	begin
		frP1.labsolutYGraph.visible := False;
		frP1.cabsolutYGraph.visible := False;
		frP1.cAbsolutYGraph.Clear;
		frp1.cAbsolutyGraph.Items.add(lowercase(trim(strpas(pbalken(ausgabefenster.liste.items[getelementgraphbalkennr(frP1.cabsolutyIn.ItemIndex)]).eigen.variable))));
		frp1.cAbsolutyGraph.itemindex := 0;
	end;
	frP1.cAbsolutYInChange(Sender);
	frP1cAbsolutXChange(self);
	if not nicht_update then zeichne_element;
end;

procedure Teigenschaftenform.frP1cAbsolutXChange(Sender: TObject);
begin
	frp1.cabsolutxchange(Sender);
	if not nicht_update then
	begin
		element.s_s.st.ref_pol := frP1.rPolar.Checked;
		element.s_s.PhiNull := frP1.eAbsolutPhiNull.Value;
		if frp1.cabsolutx.Text = cfest then
		begin
			element.s_s.st.xbez := konst;
			element.s_s.st.f_x := 0;
			element.s_s.st.xskal := '*';
			element.s_s.st.xskaltyp := nicht;
		end
		else if frp1.cabsolutx.Text = cversatz then
		begin
			if not ((element.s_s.st.xbez = konst) and ((element.s_s.st.xskal = '*') or (element.s_s.st.xskal = konstant))) then frP1.eAbsolutFaktorX.Text := Strr(Element.Startpos.X - Element.s_s.st.Null.X, 3);
			element.s_s.st.xbez := konst;
			element.s_s.st.f_x := valr(frp1.eabsolutfaktorx.Text);
			element.startpos.x := element.s_s.st.null.x + Round(element.s_s.st.f_x);
			element.s_s.st.xskal := konstant;
			element.s_s.st.xskaltyp := nicht;
		end
		else
		begin
			if not frp1.cAbsolutAlternativeSkalierungX.checked then frp1.cabsolutxwie.itemindex := maximum(0, frp1.cabsolutxwie.Items.IndexOf(trim(getonlyvarname(frp1.cabsolutx.text))));
			element.s_s.st.xbez := frP1.cabsolutx.Text;
			element.s_s.st.f_x := valr(frP1.eabsolutfaktorx.Text);
			element.s_s.st.xskal := frP1.cabsolutxwie.Text;
			if frP1.rabsolutxbereich.Checked then element.s_s.st.xskaltyp := bereich;
			if frP1.rabsolutxin.Checked then if frP1.labsolutxgraph.visible then element.s_s.st.xskaltyp := graph
				else element.s_s.st.xskaltyp := balken;
			if frP1.rabsolutxwiey.Checked then element.s_s.st.xskaltyp := wiey;
		end;
		if frp1.cabsoluty.Text = cfest then
		begin
			element.s_s.st.ybez := konst;
			element.s_s.st.f_y := 0;
			element.s_s.st.yskal := '*';
			element.s_s.st.yskaltyp := nicht;
		end
		else if frp1.cabsoluty.Text = cversatz then
		begin
			if not ((element.s_s.st.ybez = konst) and ((element.s_s.st.yskal = '*') or (element.s_s.st.yskal = konstant))) then frP1.eAbsolutFaktorY.Text := Strr(Element.Startpos.Y - Element.s_s.st.Null.Y, 3);
			element.s_s.st.ybez := konst;
			element.s_s.st.f_y := valr(frp1.eabsolutfaktory.Text);
			element.startpos.y := element.s_s.st.null.y + Round(element.s_s.st.f_y);
			element.s_s.st.yskal := konstant;
			element.s_s.st.yskaltyp := nicht;
		end
		else
		begin
			if not frp1.cAbsolutAlternativeSkalierungy.checked then frp1.cabsolutywie.itemindex := maximum(0, frp1.cabsolutywie.Items.IndexOf(trim(getonlyvarname(frp1.cabsoluty.text))));
			if not frP1.rPolar.Checked then frp1.cabsolutalternativeskalierungy.Checked := trim(getonlyvarname(frp1.cabsoluty.Text)) <> trim(getonlyvarname(frp1.cabsolutywie.Text));
			frp1.cabsolutywie.Visible := frp1.cabsolutalternativeskalierungy.checked and frp1.cabsolutalternativeskalierungy.visible;
			element.s_s.st.ybez := frP1.cabsoluty.Text;
			element.s_s.st.f_y := valr(frP1.eabsolutfaktory.Text);
			element.s_s.st.yskal := frP1.cabsolutywie.Text;
			if frP1.rabsolutybereich.Checked then element.s_s.st.yskaltyp := bereich;
			if frP1.rabsolutyin.Checked then if frP1.labsolutygraph.visible then element.s_s.st.yskaltyp := graph
				else element.s_s.st.yskaltyp := balken;
			if frP1.rabsolutywiex.Checked then element.s_s.st.yskaltyp := wiex;
		end;
		element.s_s.st.xFenster := getelementgraphbalkennr(frP1.cabsolutxin.ItemIndex);
		element.s_s.st.yFenster := getelementgraphbalkennr(frP1.cabsolutyin.ItemIndex);
		element.s_s.st.xgraphbez_x := trim(copy(frP1.cabsolutxgraph.Text, 1,pos('->', frP1.cabsolutxgraph.Text) - 2));
		element.s_s.st.xgraphbez_y := trim(copy(frP1.cabsolutxgraph.Text, pos('->', frP1.cabsolutxgraph.Text) + 3,entry));
		element.s_s.st.ygraphbez_x := trim(copy(frP1.cabsolutygraph.Text, 1,pos('->', frP1.cabsolutygraph.Text) - 2));
		element.s_s.st.ygraphbez_y := trim(copy(frP1.cabsolutygraph.Text, pos('->', frP1.cabsolutygraph.Text) + 3,entry));
		Element.Skalierung_festlegen;
		Element.AktualisiereSkalen(AusgabeFenster.Liste);
	end;
	frp1.cabsolutalternativeskalierungx.Checked := (frp1.cabsolutx.Text <> cfest) and (frp1.cabsolutx.Text <> cversatz) and (trim(getonlyvarname(frp1.cabsolutx.Text)) <> trim(getonlyvarname(frp1.cabsolutxwie.Text)));
	frp1.cabsolutxwie.Visible := frp1.cabsolutalternativeskalierungx.checked and frp1.cabsolutalternativeskalierungx.visible;
	if not frP1.rPolar.Checked then frp1.cabsolutalternativeskalierungy.Checked := (frp1.cabsoluty.Text <> cfest) and (frp1.cabsoluty.Text <> cversatz) and (trim(getonlyvarname(frp1.cabsoluty.Text)) <> trim(getonlyvarname(frp1.cabsolutywie.Text)));
	frp1.cabsolutywie.Visible := frp1.cabsolutalternativeskalierungy.checked and frp1.cabsolutalternativeskalierungy.visible;

	frp1.lx.font.color := clblack;
	frp1.labsolutalternativeskalierungx.font.color := clblack;
	frp1.labsolutxgraph.font.color := clblack;
	p1xok := True;
	if frp1.px.Visible and (((gross(trim(getonlyvarname(frp1.cAbsolutXWie.Text))) <> gross(trim(getxbezfromgraph(frp1.cabsolutxgraph.Text)))) and
		(gross(trim(getonlyvarname(frp1.cAbsolutXWie.Text))) <> gross(trim(getybezfromgraph(frp1.cabsolutxgraph.Text)))) and frp1.cabsolutxwie.visible and frp1.rAbsolutXIn.Checked and frp1.cabsolutxgraph.visible) or
		((gross(trim(getonlyvarname(frp1.cAbsolutXWie.Text))) <> gross(trim(frp1.cabsolutxgraph.Text))) and frp1.cabsolutxwie.visible and frp1.rAbsolutXIn.Checked and not frp1.cabsolutxgraph.visible)) then
	begin
		frp1.labsolutalternativeskalierungx.font.color := clred;
		frp1.labsolutxgraph.font.color := clred;
		p1xok := False;
	end;
	if frp1.px.Visible and (((gross(trim(getonlyvarname(frp1.cAbsolutX.Text))) <> gross(trim(getxbezfromgraph(frp1.cabsolutxgraph.Text)))) and
		(gross(trim(getonlyvarname(frp1.cAbsolutX.Text))) <> gross(trim(getybezfromgraph(frp1.cabsolutxgraph.Text)))) and not frp1.cabsolutxwie.visible and frp1.rAbsolutXIn.Checked and frp1.cabsolutxgraph.visible) or
		((gross(trim(getonlyvarname(frp1.cAbsolutX.Text))) <> gross(trim(frp1.cabsolutxgraph.Text))) and not frp1.cabsolutxwie.visible and frp1.rAbsolutXIn.Checked and not frp1.cabsolutxgraph.visible)) then
	begin
		frp1.lx.font.color := clred;
		frp1.labsolutxgraph.font.color := clred;
		p1xok := False;
	end;

	frp1.ly.font.color := clblack;
	frp1.labsolutalternativeskalierungy.font.color := clblack;
	frp1.labsolutygraph.font.color := clblack;
	p1yok := True;
	if frp1.py.Visible and (((gross(trim(getonlyvarname(frp1.cAbsolutyWie.Text))) <> gross(trim(getxbezfromgraph(frp1.cabsolutygraph.Text)))) and
		(gross(trim(getonlyvarname(frp1.cAbsolutyWie.Text))) <> gross(trim(getybezfromgraph(frp1.cabsolutygraph.Text)))) and frp1.cabsolutywie.visible and frp1.rAbsolutyIn.Checked and frp1.cabsolutygraph.visible) or
		((gross(trim(getonlyvarname(frp1.cAbsolutyWie.Text))) <> gross(trim(frp1.cabsolutygraph.Text))) and frp1.cabsolutywie.visible and frp1.rAbsolutyIn.Checked and not frp1.cabsolutygraph.visible)) then
	begin
		frp1.labsolutalternativeskalierungy.font.color := clred;
		frp1.labsolutygraph.font.color := clred;
		p1yok := False;
	end;
	if frp1.py.Visible and (((gross(trim(getonlyvarname(frp1.cAbsoluty.Text))) <> gross(trim(getxbezfromgraph(frp1.cabsolutygraph.Text)))) and
		(gross(trim(getonlyvarname(frp1.cAbsoluty.Text))) <> gross(trim(getybezfromgraph(frp1.cabsolutygraph.Text)))) and not frp1.cabsolutywie.visible and frp1.rAbsolutyIn.Checked and frp1.cabsolutygraph.visible) or
		((gross(trim(getonlyvarname(frp1.cAbsoluty.Text))) <> gross(trim(frp1.cabsolutygraph.Text))) and not frp1.cabsolutywie.visible and frp1.rAbsolutyIn.Checked and not frp1.cabsolutygraph.visible)) then
	begin
		frp1.ly.font.color := clred;
		frp1.labsolutygraph.font.color := clred;
		p1yok := False;
	end;
	enamechange(self);
end;

procedure Teigenschaftenform.frP1rAbsolutXBereichClick(Sender: TObject);
begin
	frP1.rAbsolutXWieYClick(Sender);
	frP1cAbsolutXChange(self);
	if not nicht_update then zeichne_element;
end;

procedure Teigenschaftenform.frP1rAbsolutYBereichClick(Sender: TObject);
begin
	frP1.rAbsolutYWieXClick(Sender);
	frP1cAbsolutXChange(self);
	if not nicht_update then zeichne_element;
end;

procedure Teigenschaftenform.frP1cAbsolutYGraphChange(Sender: TObject);
begin
	frP1.cAbsolutYInChange(Sender);
	frP1cAbsolutXChange(self);
end;

procedure Teigenschaftenform.frP2cAbsolutXChange(Sender: TObject);
begin
	frp2.cabsolutxchange(Sender);
	if not nicht_update then
	begin
		endposition.st.ref_pol := frP2.rPolar.Checked;
		endposition.PhiNull := frP2.eAbsolutPhiNull.Value;
		if frp2.cabsolutx.Text = cfest then
		begin
			endposition.st.xbez := konst;
			endposition.st.f_x := 0;
			endposition.st.xskal := '*';
			endposition.st.xskaltyp := nicht;
		end
		else if frp2.cabsolutx.Text = cversatz then
		begin
			if not ((endposition.st.xbez = konst) and ((endposition.st.xskal = '*') or (endposition.st.xskal = konstant))) then
				if element.typ = ed_vektor_reihe then frP2.eAbsolutFaktorX.Text := Strr(PVektor_Reihe(Element).Reihe_Endpos.X - PVektor_Reihe(Element).es_s.st.Null.X, 3)
					else frP2.eAbsolutFaktorX.Text := Strr(Element.Endpos.X - Element.e_s.st.Null.X, 3);
			endposition.st.xbez := konst;
			endposition.st.f_x := valr(frp2.eabsolutfaktorx.Text);
			if element.typ = ed_vektor_reihe then pvektor_reihe(element).reihe_endpos.x := pvektor_reihe(element).es_s.st.null.x + Round(pvektor_reihe(element).es_s.st.f_x)
				else element.endpos.x := element.e_s.st.null.x + Round(element.e_s.st.f_x);
			endposition.st.xskal := konstant;
			endposition.st.xskaltyp := nicht;
		end
		else
		begin
			if not frp2.cAbsolutAlternativeSkalierungX.checked then frp2.cabsolutxwie.itemindex := maximum(0, frp2.cabsolutxwie.Items.IndexOf(trim(getonlyvarname(frp2.cabsolutx.text))));
			endposition.st.xbez := frP2.cabsolutx.Text;
			endposition.st.f_x := valr(frp2.eabsolutfaktorx.Text);
			endposition.st.xskal := frp2.cabsolutxwie.Text;
			if frp2.rabsolutxbereich.Checked then endposition.st.xskaltyp := bereich;
			if frp2.rabsolutxin.Checked then if frp2.labsolutxgraph.visible then endposition.st.xskaltyp := graph
				else endposition.st.xskaltyp := balken;
			if frp2.rabsolutxwiey.Checked then endposition.st.xskaltyp := wiey;
		end;
		if frp2.cabsoluty.Text = cfest then
		begin
			endposition.st.ybez := konst;
			endposition.st.f_y := 0;
			endposition.st.yskal := '*';
			endposition.st.yskaltyp := nicht;
		end
		else if frp2.cabsoluty.Text = cversatz then
		begin
			if not ((endposition.st.ybez = konst) and ((endposition.st.yskal = '*') or (endposition.st.yskal = konstant))) then
				if element.typ = ed_vektor_reihe then frP2.eAbsolutFaktorY.Text := Strr(PVektor_Reihe(Element).Reihe_Endpos.Y - PVektor_Reihe(Element).es_s.st.Null.Y, 3)
					else frP2.eAbsolutFaktorY.Text := Strr(Element.Endpos.Y - Element.e_s.st.Null.Y, 3);
			endposition.st.ybez := konst;
			endposition.st.f_y := valr(frp2.eabsolutfaktory.Text);
			if element.typ = ed_vektor_reihe then pvektor_reihe(element).reihe_endpos.y := pvektor_reihe(element).es_s.st.null.y + Round(pvektor_reihe(element).es_s.st.f_y)
				else element.endpos.y := element.e_s.st.null.y + Round(element.e_s.st.f_y);
			endposition.st.yskal := konstant;
			endposition.st.yskaltyp := nicht;
		end
		else
		begin
			if not frp2.cAbsolutAlternativeSkalierungy.checked then frp2.cabsolutywie.itemindex := maximum(0, frp2.cabsolutywie.Items.IndexOf(trim(getonlyvarname(frp2.cabsoluty.text))));
			if not frP2.rPolar.Checked then frp2.cabsolutalternativeskalierungy.Checked := trim(getonlyvarname(frp2.cabsoluty.Text)) <> trim(getonlyvarname(frp2.cabsolutywie.Text));
			frp2.cabsolutywie.Visible := frp2.cabsolutalternativeskalierungy.checked and frp2.cabsolutalternativeskalierungy.visible;
			endposition.st.ybez := frP2.cabsoluty.Text;
			endposition.st.f_y := valr(frp2.eabsolutfaktory.Text);
			endposition.st.yskal := frp2.cabsolutywie.Text;
			if frp2.rabsolutybereich.Checked then endposition.st.yskaltyp := bereich;
			if frp2.rabsolutyin.Checked then if frp2.labsolutygraph.visible then endposition.st.yskaltyp := graph
				else endposition.st.yskaltyp := balken;
			if frp2.rabsolutywiex.Checked then endposition.st.yskaltyp := wiex;
		end;
		endposition.st.xFenster := getelementgraphbalkennr(frP2.cabsolutxin.ItemIndex);
		endposition.st.yFenster := getelementgraphbalkennr(frP2.cabsolutyin.ItemIndex);
		endposition.st.xgraphbez_x := trim(copy(frP2.cabsolutxgraph.Text, 1,pos('->', frP2.cabsolutxgraph.Text) - 2));
		endposition.st.xgraphbez_y := trim(copy(frP2.cabsolutxgraph.Text, pos('->', frP2.cabsolutxgraph.Text) + 3,entry));
		endposition.st.ygraphbez_x := trim(copy(frP2.cabsolutygraph.Text, 1,pos('->', frP2.cabsolutygraph.Text) - 2));
		endposition.st.ygraphbez_y := trim(copy(frP2.cabsolutygraph.Text, pos('->', frP2.cabsolutygraph.Text) + 3,entry));
		Element.Skalierung_festlegen;
		Element.AktualisiereSkalen(AusgabeFenster.Liste);
	end;
	frp2.cabsolutalternativeskalierungx.Checked := (frp2.cabsolutx.Text <> cfest) and (frp2.cabsolutx.Text <> cversatz) and (trim(getonlyvarname(frp2.cabsolutx.Text)) <> trim(getonlyvarname(frp2.cabsolutxwie.Text)));
	frp2.cabsolutxwie.Visible := frp2.cabsolutalternativeskalierungx.checked and frp2.cabsolutalternativeskalierungx.visible;
	if not frP2.rPolar.Checked then frp2.cabsolutalternativeskalierungy.Checked := (frp2.cabsoluty.Text <> cfest) and (frp2.cabsoluty.Text <> cversatz) and (trim(getonlyvarname(frp2.cabsoluty.Text)) <> trim(getonlyvarname(frp2.cabsolutywie.Text)));
	frp2.cabsolutywie.Visible := frp2.cabsolutalternativeskalierungy.checked and frp2.cabsolutalternativeskalierungy.visible;

	frp2.lx.font.color := clblack;
	frp2.labsolutalternativeskalierungx.font.color := clblack;
	frp2.labsolutxgraph.font.color := clblack;
	p2xok := True;
	if frp2.px.Visible and (((gross(trim(getonlyvarname(frp2.cAbsolutXWie.Text))) <> gross(trim(getxbezfromgraph(frp2.cabsolutxgraph.Text)))) and
		(gross(trim(getonlyvarname(frp2.cAbsolutXWie.Text))) <> gross(trim(getybezfromgraph(frp2.cabsolutxgraph.Text)))) and frp2.cabsolutxwie.visible and frp2.rAbsolutXIn.Checked and frp2.cabsolutxgraph.visible) or
		((gross(trim(getonlyvarname(frp2.cAbsolutXWie.Text))) <> gross(trim(frp2.cabsolutxgraph.Text))) and frp2.cabsolutxwie.visible and frp2.rAbsolutXIn.Checked and not frp2.cabsolutxgraph.visible)) then
	begin
		frp2.labsolutalternativeskalierungx.font.color := clred;
		frp2.labsolutxgraph.font.color := clred;
		p2xok := False;
	end;
	if frp2.px.Visible and (((gross(trim(getonlyvarname(frp2.cAbsolutX.Text))) <> gross(trim(getxbezfromgraph(frp2.cabsolutxgraph.Text)))) and
		(gross(trim(getonlyvarname(frp2.cAbsolutX.Text))) <> gross(trim(getybezfromgraph(frp2.cabsolutxgraph.Text)))) and not frp2.cabsolutxwie.visible and frp2.rAbsolutXIn.Checked and frp2.cabsolutxgraph.visible) or
		((gross(trim(getonlyvarname(frp2.cAbsolutX.Text))) <> gross(trim(frp2.cabsolutxgraph.Text))) and not frp2.cabsolutxwie.visible and frp2.rAbsolutXIn.Checked and not frp2.cabsolutxgraph.visible)) then
	begin
		frp2.lx.font.color := clred;
		frp2.labsolutxgraph.font.color := clred;
		p2xok := False;
	end;

	frp2.ly.font.color := clblack;
	frp2.labsolutalternativeskalierungy.font.color := clblack;
	frp2.labsolutygraph.font.color := clblack;
	p2yok := True;
	if frp2.py.Visible and (((gross(trim(getonlyvarname(frp2.cAbsolutyWie.Text))) <> gross(trim(getxbezfromgraph(frp2.cabsolutygraph.Text)))) and
		(gross(trim(getonlyvarname(frp2.cAbsolutyWie.Text))) <> gross(trim(getybezfromgraph(frp2.cabsolutygraph.Text)))) and frp2.cabsolutywie.visible and frp2.rAbsolutyIn.Checked and frp2.cabsolutygraph.visible) or
		((gross(trim(getonlyvarname(frp2.cAbsolutyWie.Text))) <> gross(trim(frp2.cabsolutygraph.Text))) and frp2.cabsolutywie.visible and frp2.rAbsolutyIn.Checked and not frp2.cabsolutygraph.visible)) then
	begin
		frp2.labsolutalternativeskalierungy.font.color := clred;
		frp2.labsolutygraph.font.color := clred;
		p2yok := False;
	end;
	if frp2.py.Visible and (((gross(trim(getonlyvarname(frp2.cAbsoluty.Text))) <> gross(trim(getxbezfromgraph(frp2.cabsolutygraph.Text)))) and
		(gross(trim(getonlyvarname(frp2.cAbsoluty.Text))) <> gross(trim(getybezfromgraph(frp2.cabsolutygraph.Text)))) and not frp2.cabsolutywie.visible and frp2.rAbsolutyIn.Checked and frp2.cabsolutygraph.visible) or
		((gross(trim(getonlyvarname(frp2.cAbsoluty.Text))) <> gross(trim(frp2.cabsolutygraph.Text))) and not frp2.cabsolutywie.visible and frp2.rAbsolutyIn.Checked and not frp2.cabsolutygraph.visible)) then
	begin
		frp2.ly.font.color := clred;
		frp2.labsolutygraph.font.color := clred;
		p2yok := False;
	end;
	enamechange(self);
end;

procedure Teigenschaftenform.frP2rAbsolutXBereichClick(Sender: TObject);
begin
	frP2.rAbsolutXWieYClick(Sender);
	frP2cAbsolutXChange(self);
	if not nicht_update then zeichne_element;
end;

procedure Teigenschaftenform.frP2cAbsolutXInChange(Sender: TObject);
var
	alt_nicht_update: Boolean;
  Source: textfile;
  line, xvar, yvar: String;
begin
	if pelement(ausgabefenster.liste.items[getelementgraphbalkennr(frP2.cabsolutXIn.ItemIndex)]).typ = ed_graph then
	begin
		frP2.labsolutXGraph.visible := True;
		frP2.cabsolutXGraph.visible := True;
		alt_nicht_update := nicht_update;
		nicht_update := True;
		frP2.cAbsolutXGraph.Clear;
		assignfile(Source, graphdat_file);
		{$I-} reset(Source);{$I+}
		if ioresult = 0 then
		begin
			while not EOF(Source) do
			begin
				readln(Source, line);
				xvar := lowercase(trim(COPY(line, 1,entry)));
				yvar := lowercase(trim(COPY(line, entry + 1,entry)));
				frP2.cabsolutxgraph.items.Add(xvar + ' -> ' + yvar);
			end;
			closefile(Source);
		end;
		frP2.cabsolutxgraph.ItemIndex := 0;
		nicht_update := alt_nicht_update;
		frP2.labsolutXGraph.visible := True;
		frP2.cabsolutXGraph.visible := True;
//    frP2.cabsolutXGraph.visible := frP2.cabsolutXGraph.items.Count > 0;
		frP2cAbsolutXGraphChange(self);
	end
	else
	begin
		frP2.labsolutXGraph.visible := False;
		frP2.cabsolutXGraph.visible := False;
		frP2.cAbsolutXGraph.Clear;
		frp2.cAbsolutXGraph.Items.add(lowercase(trim(strpas(pbalken(ausgabefenster.liste.items[getelementgraphbalkennr(frP2.cabsolutXIn.ItemIndex)]).eigen.variable))));
		frp2.cAbsolutXGraph.itemindex := 0;
	end;
  frP2.cAbsolutXInChange(Sender);
	frP2cAbsolutXChange(self);
  if not nicht_update then zeichne_element;
end;

procedure Teigenschaftenform.frP2cAbsolutXGraphChange(Sender: TObject);
begin
  frP2.cAbsolutXInChange(Sender);
  frP2cAbsolutXChange(self);
end;

procedure Teigenschaftenform.frP2rAbsolutYBereichClick(Sender: TObject);
begin
  frP2.rAbsolutYWieXClick(Sender);
  frP2cAbsolutXChange(self);
  if not nicht_update then zeichne_element;
end;

procedure Teigenschaftenform.frP2cAbsolutYInChange(Sender: TObject);
var 
	alt_nicht_update: Boolean;
  Source: textfile;
  line, xvar, yvar: String;
begin
	if pelement(ausgabefenster.liste.items[getelementgraphbalkennr(frP2.cabsolutYIn.ItemIndex)]).typ = ed_graph then
	begin
		frP2.labsolutYGraph.visible := True;
		frP2.cabsolutYGraph.visible := True;
		alt_nicht_update := nicht_update;
		nicht_update := True;
		frP2.cAbsolutYGraph.Clear;
		assignfile(Source, graphdat_file);
		{$I-} reset(Source);{$I+}
		if ioresult = 0 then
		begin
			while not EOF(Source) do
			begin
				readln(Source, line);
				xvar := lowercase(trim(COPY(line, 1,entry)));
				yvar := lowercase(trim(COPY(line, entry + 1,entry)));
				frP2.cabsolutygraph.items.Add(xvar + ' -> ' + yvar);
			end;
			closefile(Source);
		end;
		frP2.cabsolutygraph.ItemIndex := 0;
		nicht_update := alt_nicht_update;
		frP2.labsolutYGraph.visible := True;
		frP2.cabsolutYGraph.visible := True;
//    frP2.cabsolutYGraph.visible := frP2.cabsolutYGraph.items.Count > 0;
		frP2cAbsolutYGraphChange(self);
	end
	else
	begin
		frP2.labsolutYGraph.visible := False;
		frP2.cabsolutYGraph.visible := False;
		frP2.cAbsolutYGraph.Clear;
		frp2.cAbsolutyGraph.Items.add(lowercase(trim(strpas(pbalken(ausgabefenster.liste.items[getelementgraphbalkennr(frP2.cabsolutyIn.ItemIndex)]).eigen.variable))));
		frp2.cAbsolutyGraph.itemindex := 0;
	end;
	frP2.cAbsolutYInChange(Sender);
	frP2cAbsolutXChange(self);
  if not nicht_update then zeichne_element;
end;

procedure Teigenschaftenform.frP2cAbsolutYGraphChange(Sender: TObject);
begin
  frP2.cAbsolutYInChange(Sender);
  frP2cAbsolutXChange(self);
end;

procedure Teigenschaftenform.frP2bAbsolutElementnamenZeigenClick(Sender: TObject);
begin
  zeichne_element;
end;

procedure Teigenschaftenform.frP2bAbsolutNullpunktLoeschenClick(Sender: TObject);
begin
	frP2.bAbsolutNullpunktLoeschenClick(Sender);
	CheckFest(frp2.cabsolutx);
	CheckFest(frp2.cabsoluty);
	frp2.cabsolutxchange(Sender);
	with element^ do
	begin
		endposition.st.null_noch_setzen := True;
		endposition.st.ref_index := -1;
		endposition.st.null.x := endpos.x;
		endposition.st.null.y := endpos.y;
	end;
	Element.Skalierung_festlegen;
	Element.AktualisiereSkalen(AusgabeFenster.Liste);
	frP2.cAbsolutRelNullpunkt.ItemIndex := 0;
  frP2.cAbsolutRelNullpunktPunkt.ItemIndex := 0;
  zeichne_element;
  frp2.bAbsolutNullpunktLoeschen.visible := False;
end;

procedure Teigenschaftenform.frP2bAbsolutAbsNullpunktSetzenClick(Sender: TObject);
begin
	frP2.bAbsolutAbsNullpunktSetzenClick(Sender);
	CheckVersatz(frp2.cabsolutx);
	CheckVersatz(frp2.cabsoluty);
	frp2.cabsolutxchange(Sender);
	frP2.cAbsolutRelNullpunkt.ItemIndex := 0;
	frP2.cAbsolutRelNullpunktPunkt.ItemIndex := 0;
	Ausgabefenster.Abs_Nullpunkt_Justieren := True;
	if endposition.st.null_noch_setzen or (endposition.st.ref_index <> -1) then
	begin
		if element.typ = ed_vektor_reihe then Ausgabefenster.Abs_Nullpunkt := pvektor_reihe(element).reihe_endpos
		else Ausgabefenster.Abs_Nullpunkt := element.endpos;
	end
	else Ausgabefenster.Abs_Nullpunkt := s2l(endposition.st.null);
	with element^ do
	begin
		endposition.st.null_noch_setzen := True;
		endposition.st.ref_index := -1;
		if element.typ = ed_vektor_reihe then
		begin
			endposition.st.null.x := pvektor_reihe(element).reihe_endpos.x;
			endposition.st.null.y := pvektor_reihe(element).reihe_endpos.y;
		end
		else
		begin
			endposition.st.null.x := endpos.x;
			endposition.st.null.y := endpos.y;
		end;
		endmarkiert^ := True;
	end;
	pakmaform.sperre_eingaben := seabsnullpunkt;
	modalresult := mrIgnore;
end;

procedure Teigenschaftenform.frP2bAbsolutRelNullpunktClick(Sender: TObject);
var 
  alt_nicht_update, temp_e_markiert: Boolean;
begin
	if frP2.bAbsolutRelNullpunkt.down then
	begin
		frP2.bAbsolutRelNullpunktClick(Sender);
		CheckVersatz(frp2.cabsolutx);
		CheckVersatz(frp2.cabsoluty);
		frp2.cabsolutxchange(Sender);
    endposition.st.null_noch_setzen := False;
    endposition.st.ref_index := maximum(0,ausgabefenster.bezug_index);
    endposition.st.ref_punkt := ausgabefenster.bezug_punkt;
		alt_nicht_update := nicht_update;
    nicht_update := True;
    frP2.cabsolutrelnullpunkt.ItemIndex := maximum(0,getelementgraphindex(endposition.st.ref_index));
		nicht_update := alt_nicht_update;
		frP2cabsolutrelnullpunktchange(self);
		if pelement(ausgabefenster.liste.items[endposition.st.ref_index]).typ = ed_graph then frP2.cabsolutrelnullpunktPunkt.ItemIndex := maximum(0,Integer(endposition.st.ref_punkt) - 1)
		else case endposition.st.ref_punkt of
				startp: frP2.cabsolutrelnullpunktPunkt.ItemIndex := 0;
				endp: if pelement(ausgabefenster.liste.at(endposition.st.ref_index)).typ <> ed_vektor_reihe then frP2.cabsolutrelnullpunktPunkt.ItemIndex := 1
					else frP2.cabsolutrelnullpunktPunkt.ItemIndex := 2;
				reihe_endp: frP2.cabsolutrelnullpunktPunkt.ItemIndex := 1;
			end;
		temp_e_markiert := endmarkiert^;
		endmarkiert^ := True;
		element.setze_relativen_nullpunkt(endposition.st.ref_index, endposition.st.ref_punkt);
		endmarkiert^ := temp_e_markiert;
		Element.Skalierung_festlegen;
		Element.AktualisiereSkalen(AusgabeFenster.Liste);
		zeichne_element;
	end;
	frP2.bAbsolutRelNullpunkt.down := True;
	frp2.bAbsolutNullpunktLoeschen.visible := True;
end;

procedure Teigenschaftenform.frP2cAbsolutRelNullpunktChange(Sender: TObject);
var
	alt_nicht_update, temp_e_markiert, temp_s_markiert: Boolean;
begin
	alt_nicht_update := nicht_update;
	nicht_update := True;
	verbindung_bezug_index := getelementgraphnr(frP2.cabsolutrelnullpunkt.ItemIndex);
	frP2.cabsolutrelnullpunktpunkt.Clear;
	case pelement(ausgabefenster.liste.items[verbindung_bezug_index]).typ of
		ed_text, ed_bitmap, ed_benutzer_bitmap, ed_video: frP2.cabsolutrelnullpunktpunkt.items.add('P1');
		ed_zlinie, ed_zrechteck, ed_dreieck, ed_vektor, ed_feder, ed_skala, ed_widerstandkette, ed_kreis, ed_pfeil, ed_pfeilNeu, ed_uhr:
		begin
			frP2.cabsolutrelnullpunktpunkt.items.add('P1');
			frP2.cabsolutrelnullpunktpunkt.items.add('P2');
		end;
		ed_vektor_reihe:
		begin
			frP2.cabsolutrelnullpunktpunkt.items.add('P1');
			frP2.cabsolutrelnullpunktpunkt.items.add('P2');
			frP2.cabsolutrelnullpunktpunkt.items.add('P3');
		end;
		ed_graph: frP2.cabsolutrelnullpunktpunkt.items.AddStrings(frP2.cAbsolutXGraph.items);
	end;
	frP2.cabsolutrelnullpunktpunkt.ItemIndex := 0;
	nicht_update := alt_nicht_update;
	frP2cabsolutrelnullpunktpunktchange(self);
	if pelement(ausgabefenster.liste.at(verbindung_bezug_index)).typ = ed_graph then verbindung_bezug_punkt := tverb_punkt(1)
	else verbindung_bezug_punkt := startp;
	frP2.cabsolutrelnullpunktpunkt.visible := (frP2.cabsolutrelnullpunktpunkt.items.Count > 0) and frP2.bAbsolutRelNullpunkt.down and frP2.babsolut.down;
	if not nicht_update and frP2.babsolutrelnullpunkt.down then with element^ do
		begin
			temp_e_markiert := endmarkiert^;
			temp_s_markiert := s_markiert;
			endmarkiert^ := True;
			s_markiert := False;
			setze_relativen_nullpunkt(verbindung_bezug_index, verbindung_bezug_punkt);
			endmarkiert^ := temp_e_markiert;
			s_markiert := temp_s_markiert;
			Element.Skalierung_festlegen;
			Element.AktualisiereSkalen(AusgabeFenster.Liste);
			zeichne_element;
		end;
end;

procedure Teigenschaftenform.frP2cAbsolutRelNullpunktPunktChange(Sender: TObject);
var 
  temp_e_markiert, temp_s_markiert: Boolean;
begin
	if not nicht_update and frP2.babsolutrelnullpunkt.down then with element^ do
		begin
			if pelement(ausgabefenster.liste.at(endposition.st.ref_index)).typ = ed_graph then verbindung_bezug_punkt := tverb_punkt(maximum(1,frp2.cabsolutrelnullpunktpunkt.ItemIndex + 1))
			else case frP2.cabsolutrelnullpunktpunkt.ItemIndex of
					0: verbindung_bezug_punkt := startp;
					1: if pelement(ausgabefenster.liste.at(endposition.st.ref_index)).typ <> ed_vektor_reihe then verbindung_bezug_punkt := endp
						else verbindung_bezug_punkt := reihe_endp;
					2: verbindung_bezug_punkt := endp;
				end;
			temp_e_markiert := endmarkiert^;
			temp_s_markiert := s_markiert;
			endmarkiert^ := True;
			s_markiert := False;
			verbindung_bezug_index := getelementgraphnr(frP2.cabsolutrelnullpunkt.ItemIndex);
			setze_relativen_nullpunkt(verbindung_bezug_index, verbindung_bezug_punkt);
			nicht_update := true;
			if element.typ = ed_vektor_reihe then
			begin
				if frP2.cAbsolutX.Text = cVersatz then frP2.eAbsolutFaktorX.Text := Strr(PVektor_Reihe(Element).Reihe_Endpos.X - PVektor_Reihe(Element).es_s.st.Null.X, 3);
				if frP2.cAbsolutY.Text = cVersatz then frP2.eAbsolutFaktorY.Text := Strr(PVektor_Reihe(Element).Reihe_Endpos.Y - PVektor_Reihe(Element).es_s.st.Null.Y, 3);
			end
			else
			begin
				if frP2.cAbsolutX.Text = cVersatz then frP2.eAbsolutFaktorX.Text := Strr(Element.Endpos.X - Element.e_s.st.Null.X, 3);
				if frP2.cAbsolutY.Text = cVersatz then frP2.eAbsolutFaktorY.Text := Strr(Element.Endpos.Y - Element.e_s.st.Null.Y, 3);
			end;
			nicht_update := false;
			endmarkiert^ := temp_e_markiert;
			s_markiert := temp_s_markiert;
			zeichne_element;
		end;
end;

procedure Teigenschaftenform.cRVSpitzeClick(Sender: TObject);
begin
  if not nicht_update then with pvektor_reihe(element)^ do
    begin
      liniendicke := vali(crvbreite.Text);
      if crvfarbe.ItemIndex <> 8 then l_farbe := getfarbe(crvfarbe.ItemIndex);
      l_ss_breite := vali(crvssbreite.Text);
      if crvssfarbe.ItemIndex <> 8 then l_ss_farbe := getfarbe(crvssfarbe.ItemIndex);
      l_ff_breite := vali(crvffbreite.Text);
      if crvfffarbe.ItemIndex <> 8 then l_ff_farbe := getfarbe(crvfffarbe.ItemIndex);
      res_vek_breite := vali(crvresvektorbreite.Text);
      if crvresvektorfarbe.ItemIndex <> 8 then res_vek_farbe := getfarbe(crvresvektorfarbe.ItemIndex);
      spitze := crvspitze.Checked;
      fuss := crvfuss.Checked;
      l_ss := crvspitzezuspitze.Checked;
      l_ff := crvfusszufuss.Checked;
      res_vek := crvresvektor.Checked;
      xoffset := eRVBitmapXUrsprung.Value;
      yoffset := eRVBitmapYUrsprung.Value;
      zeichne_element;
    end;
	zeichne_farbe_glyph(brvfarbe, pvektor_reihe(element).l_farbe);
  zeichne_farbe_glyph(brvresvektorfarbe, pvektor_reihe(element).res_vek_farbe);
  zeichne_farbe_glyph(brvssfarbe, pvektor_reihe(element).l_ss_farbe);
  zeichne_farbe_glyph(brvfffarbe, pvektor_reihe(element).l_ff_farbe);

  crvresvektorbreite.visible := crvvektorkette.Checked and crvresvektor.Checked;
  crvresvektorfarbe.visible := crvvektorkette.Checked and crvresvektor.Checked;
  brvresvektorfarbe.visible := crvresvektorfarbe.visible;
  crvssbreite.visible := crvspitzezuspitze.Checked;
  crvssfarbe.visible := crvspitzezuspitze.Checked;
  brvssfarbe.visible := crvssfarbe.visible;
  crvffbreite.visible := crvfusszufuss.Checked;
  crvfffarbe.visible := crvfusszufuss.Checked;
  brvfffarbe.visible := crvfffarbe.visible;

  cgfarbe.foregroundindex := cgfarbe.ColorToIndex(element.l_farbe);
  zeichne_farbe_glyph(blinienfarbe, element.l_farbe);

  lliniendicke.visible := element.liniendicke <= 4;
  if bliniendicke.down and not lliniendicke.visible then blinienfarbeclick(self);
  bliniendicke.visible := lliniendicke.visible;
  llinienart.visible := element.liniendicke = 1;
  if blinienart.down and not llinienart.visible then blinienfarbeclick(self);
  blinienart.visible := llinienart.visible;
  case element.liniendicke of
    0:
    begin
      bkeine.down := True;
      bkeineclick(self);
    end;
    1:
		begin
      bduenn.down := True;
      bduennclick(self);
    end;
    2:
    begin
      bmittel.down := True;
      bmittelclick(self);
    end;
    3:
    begin
      bdick.down := True;
      bmittelclick(self);
    end;
    4:
    begin
      bsehrdick.down := True;
      bmittelclick(self);
    end;
  end;
end;

procedure Teigenschaftenform.CRVBreiteKeyPress(Sender: TObject;
  var Key: Char);
begin
  if not (key in ['0'..'9', '+', '-']) then
  begin
    if Ord(key) <> 8 then key := chr(0);
  end;
end;

procedure Teigenschaftenform.rRVKartesischClick(Sender: TObject);
begin
	if not nicht_update then with pvektor_reihe(element)^ do
	begin
		polar := rrvpolar.Checked;
		winkel_summe := crvwinkelsummieren.Checked;
		e_s.st.typ := absolut;
		e_s.st.xbez := trim(crvx.Text);
		e_s.st.ybez := trim(crvy.Text);
		e_s.st.f_xb := valr(trim(ervfaktorx.Text));
		e_s.st.f_yb := valr(trim(ervfaktory.Text));
		Element.Skalierung_festlegen;
		Element.AktualisiereSkalen(AusgabeFenster.Liste);
	end;
	if rRVKartesisch.Checked then
	begin
		lRVx.Caption := 'x-K&omponente';
		lRVy.Caption := 'y-Ko&mponente';

	end
	else
	begin
		lRVx.Caption := 'r-K&omponente';
		lRVy.Caption := 'phi-Ko&mponente';
	end;
end;

procedure Teigenschaftenform.cRVAnzahlChange(Sender: TObject);
var 
  Element_anzahl_n: Integer;
  p0: pElt_Item;
	vektorkette_merk: Boolean;
begin
  crvresvektor.visible := crvvektorkette.Checked;
  crvresvektorbreite.visible := crvvektorkette.Checked and crvresvektor.Checked;
  crvresvektorfarbe.visible := crvvektorkette.Checked and crvresvektor.Checked;
  brvresvektorfarbe.visible := crvresvektorfarbe.visible;
  crvssbreite.visible := crvspitzezuspitze.Checked;
  crvssfarbe.visible := crvspitzezuspitze.Checked;
  brvssfarbe.visible := crvssfarbe.visible;
  crvffbreite.visible := crvfusszufuss.Checked;
  crvfffarbe.visible := crvfusszufuss.Checked;
  brvfffarbe.visible := crvfffarbe.visible;

(*	crvspitzezuspitze.visible:=not crvvektorkette.checked;
	crvssbreite.visible:=not crvvektorkette.checked;
	crvssfarbe.visible:=not crvvektorkette.checked;
	crvfusszufuss.visible:=not crvvektorkette.checked;
	crvffbreite.visible:=not crvvektorkette.checked;
	crvfffarbe.visible:=not crvvektorkette.checked;*)
  if not nicht_update then with pvektor_reihe(element)^ do
    begin
      element_anzahlbez := trim(cRVAnzahl.Text);
      vektorkette_merk := vektorkette;
      vektorkette := crvvektorkette.Checked;
      if vali(trim(cRVAnzahl.Text)) <> 0 then
      begin
        Element_Anzahl_n := vali(trim(cRVAnzahl.Text));
        if Element_Anzahl_n < 1 then Element_Anzahl_n := 1;
        if Element_Anzahl_n > 250 then Element_Anzahl_n := 250;
      end
      else Element_Anzahl_n := Element_Anzahl;
			if vektorkette_merk = vektorkette then Element_Anzahl_aendern(Element_Anzahl_n - Element_Anzahl)
      else
      begin
        Element_Anzahl_aendern(1 - Element_Anzahl);
        Element_Anzahl_aendern(Element_Anzahl_n - 1)
      end;
      if not vektorkette then
      begin
        p0 := PElt_Item(Reihe^.at(0));
        p0^.e_sR^.st_R.pos_ := endpos;
      end;
      Element_Anzahl_neu := Element_Anzahl;
      zeichne_element;
    end;
end;

procedure Teigenschaftenform.bRVBitmapZuweisenClick(Sender: TObject);
var 
  geladen: Boolean;
begin
  if pvektor_reihe(element).bild_datei <> '' then
  begin
    ldBenutzerBitmapZuweisen.InitialDir := getdirfromfile(pvektor_reihe(element).bild_datei);
    ldBenutzerBitmapZuweisen.filename := getnamefromfile(pvektor_reihe(element).bild_datei);
  end
  else
  begin
    ldBenutzerBitmapZuweisen.InitialDir := pd;
    ldBenutzerBitmapZuweisen.filename := '';
  end;
  if ldBenutzerBitmapZuweisen.Execute then
	begin
    if pos('.', ldBenutzerBitmapZuweisen.filename) = 0 then ldBenutzerBitmapZuweisen.filename := ldBenutzerBitmapZuweisen.filename + '.bmp';
    screen.cursor := crhourglass;
    geladen := True;
    if fileexists(td + '\rv' + stri(pvektor_reihe(element).bitmap_nr) + '.tmp') then datei_loeschen(td + '\rv' + stri(pvektor_reihe(element).bitmap_nr) + '.tmp');
    if komprimiere(ldBenutzerBitmapZuweisen.filename, td + '\rv' + stri(pvektor_reihe(element).bitmap_nr) + '.tmp') <> -1 then
    begin
      pvektor_reihe(element).bild_datei := ldBenutzerBitmapZuweisen.filename;
    end
    else geladen := False;
    if not geladen then Messagedlg('Fehler beim Laden des Bildes', mtError, [mbOK], 0)
    else
    begin
      bRVBitmapLoeschen.visible := True;
      bRVBitmapExportieren.visible := True;
      bRVHorizontalGespiegelt.visible := True;
      bRVVertikalGespiegelt.visible := True;
      lRVBitmapXUrsprung.visible := True;
      eRVBitmapXUrsprung.visible := True;
      lRVBitmapYUrsprung.visible := True;
      eRVBitmapYUrsprung.visible := True;

			if pvektor_reihe(element).bild_dc = 0 then pvektor_reihe(element).bild := tbitmap.Create;
			pvektor_reihe(element).maske_erstellen;
      pvektor_reihe(element).alt_horizontal := False;
      pvektor_reihe(element).alt_vertikal := False;
      bRVHorizontalGespiegelt.down := False;
      bRVVertikalGespiegelt.down := False;
    end;
    screen.cursor := crdefault;
    zeichne_element;
	end;
  screen.cursor := crdefault;
end;

procedure Teigenschaftenform.bRVBitmapLoeschenClick(Sender: TObject);
begin
  if fileexists(td + '\rv' + stri(pvektor_reihe(element).bitmap_nr) + '.tmp') then datei_loeschen(td + '\rv' + stri(pvektor_reihe(element).bitmap_nr) + '.tmp');
  pvektor_reihe(element)^.bild.Free;
  pvektor_reihe(element)^.bild_datei := '';
  pvektor_reihe(element)^.bild_dc := 0;
  pvektor_reihe(element)^.bild_breite := 0;
  pvektor_reihe(element)^.bild_hoehe := 0;
  bRVBitmapLoeschen.visible := False;
  bRVBitmapExportieren.visible := False;
  bRVHorizontalGespiegelt.down := False;
  bRVHorizontalGespiegelt.visible := False;
  bRVVertikalGespiegelt.down := False;
  bRVVertikalGespiegelt.visible := False;
  lRVBitmapXUrsprung.visible := False;
  eRVBitmapXUrsprung.Value := 0;
  eRVBitmapXUrsprung.visible := False;
  lRVBitmapYUrsprung.visible := False;
  eRVBitmapYUrsprung.Value := 0;
  eRVBitmapYUrsprung.visible := False;
  zeichne_element;
end;

procedure Teigenschaftenform.bRVBitmapExportierenClick(Sender: TObject);
begin
  if pvektor_reihe(element).bild_dc <> 0 then if sdBenutzerBitmapExportieren.Execute then if pos('.', sdBenutzerBitmapExportieren.filename) = 0 then
        entkomprimiere(td + '\rv' + stri(pvektor_reihe(element).bitmap_nr) + '.tmp', sdBenutzerBitmapExportieren.filename + '.bmp')
			else entkomprimiere(td + '\rv' + stri(pvektor_reihe(element).bitmap_nr) + '.tmp', sdBenutzerBitmapExportieren.filename)
  end;

procedure Teigenschaftenform.bRVHorizontalGespiegeltClick(Sender: TObject);
begin
  if not nicht_update then with pvektor_reihe(element)^ do
    begin
      screen.cursor := crhourglass;
      horizontal_gespiegelt := bRVHorizontalGespiegelt.down;
      vertikal_gespiegelt := bRVVertikalGespiegelt.down;
      spiegeln(pvektor_reihe(element).alt_horizontal, pvektor_reihe(element).alt_vertikal);
      alt_horizontal := bRVHorizontalGespiegelt.down;
      alt_vertikal := bRVVertikalGespiegelt.down;
      zeichne_element;
      screen.cursor := crdefault;
    end;
end;

procedure Teigenschaftenform.bRVResVektorFarbeClick(Sender: TObject);
begin
  farbdialog.Caption := 'Farbe für resultierenden Vektor auswählen';
  farbdialog.color := pvektor_reihe(element).res_vek_farbe;
  if farbdialog.showmodal = mrOk then
  begin
    cRVResVektorFarbe.ItemIndex := 8;
    pvektor_reihe(element).res_vek_farbe := farbdialog.color;
    zeichne_farbe_glyph(brvresvektorfarbe, pvektor_reihe(element).res_vek_farbe);
    setfarbe_andere(crvresvektorfarbe, pvektor_reihe(element).res_vek_farbe);
    zeichne_element;
  end;
end;

procedure Teigenschaftenform.cRVResVektorFarbeClick(Sender: TObject);
begin
  if crvresvektorfarbe.ItemIndex = 8 then brvresvektorfarbeclick(self);
end;

procedure Teigenschaftenform.bRVSSFarbeClick(Sender: TObject);
begin
  farbdialog.Caption := 'Farbe für Linie von Spitze zu Spitze auswählen';
  farbdialog.color := pvektor_reihe(element).l_ss_farbe;
  if farbdialog.showmodal = mrOk then
  begin
    crvssFarbe.ItemIndex := 8;
    pvektor_reihe(element).l_ss_farbe := farbdialog.color;
    zeichne_farbe_glyph(brvssfarbe, pvektor_reihe(element).l_ss_farbe);
    setfarbe_andere(crvssfarbe, pvektor_reihe(element).l_ss_farbe);
    zeichne_element;
  end;
end;

procedure Teigenschaftenform.cRVSSFarbeClick(Sender: TObject);
begin
  if crvssfarbe.ItemIndex = 8 then brvssfarbeclick(self);
end;

procedure Teigenschaftenform.bRVFFFarbeClick(Sender: TObject);
begin
  farbdialog.Caption := 'Farbe für Linie von Fuß zu Fuß auswählen';
  farbdialog.color := pvektor_reihe(element).l_ff_farbe;
  if farbdialog.showmodal = mrOk then
  begin
		crvffFarbe.ItemIndex := 8;
    pvektor_reihe(element).l_ff_farbe := farbdialog.color;
    zeichne_farbe_glyph(brvfffarbe, pvektor_reihe(element).l_ff_farbe);
    setfarbe_andere(crvfffarbe, pvektor_reihe(element).l_ff_farbe);
    zeichne_element;
  end;
end;

procedure Teigenschaftenform.cRVFFFarbeClick(Sender: TObject);
begin
  if crvfffarbe.ItemIndex = 8 then brvfffarbeclick(self);
end;

procedure Teigenschaftenform.bRVFarbeClick(Sender: TObject);
begin
	farbdialog.Caption := 'Farbe für Einzelvektor auswählen';
  farbdialog.color := pvektor_reihe(element).l_farbe;
  if farbdialog.showmodal = mrOk then
  begin
		cRVFarbe.ItemIndex := 8;
		pvektor_reihe(element).l_farbe := farbdialog.color;
		zeichne_farbe_glyph(brvfarbe, pvektor_reihe(element).l_farbe);
		setfarbe_andere(crvfarbe, pvektor_reihe(element).l_farbe);
		Nicht_Update := True;
		cgfarbe.foregroundindex := cgfarbe.ColorToIndex(element.l_farbe);
		Nicht_Update := False;
		zeichne_farbe_glyph(blinienfarbe, element.l_farbe);
    zeichne_element;
  end;
end;

procedure Teigenschaftenform.cRVFarbeClick(Sender: TObject);
begin
  if crvfarbe.ItemIndex = 8 then brvfarbeclick(self);
end;

procedure Teigenschaftenform.FormResize(Sender: TObject);
begin
  bok.left := clientwidth div 2 - 82;
  babbruch.left := clientwidth div 2 + 8;
end;

procedure Teigenschaftenform.frP1cFixiertBildhintergrundClick(Sender: TObject);
begin
  if not nicht_update then
  begin
    element.in_hintergrund_zeichnen := frp1.cfixiertbildhintergrund.Checked and (Element.Typ <> ed_Video);
    zeichne_element;
  end;
end;

procedure Teigenschaftenform.frP2cFixiertBildhintergrundClick(Sender: TObject);
begin
  if not nicht_update then
  begin
    element.in_hintergrund_zeichnen := frp2.cfixiertbildhintergrund.Checked and (Element.Typ <> ed_Video);
    zeichne_element;
  end;
end;

procedure Teigenschaftenform.frP2bAbsolutWaehlenClick(Sender: TObject);
begin
	frP2.bAbsolutWaehlenClick(Sender);
	CheckVersatz(frp2.cabsolutx);
	CheckVersatz(frp2.cabsoluty);
	frp2.cabsolutxchange(Sender);
  //	frP2.cAbsolutRelNullpunkt.itemindex:=0;
  //	frP2.cAbsolutRelNullpunktPunkt.itemindex:=0;
  with element^ do
  begin
    endposition.st.null_noch_setzen := False;
    endposition.st.ref_index := 0;
    endposition.st.null.x := startpos.x;
    endposition.st.null.y := startpos.y;
    s_markiert := False;
    endmarkiert^ := False;
    markiert := False;
  end;
  pakmaform.sperre_eingaben := serelnullpunkt;
  modalresult := mrIgnore;
end;

procedure Teigenschaftenform.frP1bAbsolutWaehlenClick(Sender: TObject);
begin
	frP1.bAbsolutWaehlenClick(Sender);
	CheckVersatz(frp1.cabsolutx);
	CheckVersatz(frp1.cabsoluty);
	frP1.cabsolutxchange(Sender);
	//	frP1.cAbsolutRelNullpunkt.itemindex:=0;
	//	frP1.cAbsolutRelNullpunktPunkt.itemindex:=0;
	with element^ do
	begin
		s_s.st.null_noch_setzen := False;
		s_s.st.ref_index := 0;
		s_s.st.null.x := startpos.x;
		s_s.st.null.y := startpos.y;
		s_markiert := False;
		endmarkiert^ := False;
		markiert := False;
	end;
	pakmaform.sperre_eingaben := serelnullpunkt;
	modalresult := mrIgnore;
end;

procedure Teigenschaftenform.frP1bNachlaeuferWaehlenClick(Sender: TObject);
begin
	with element^ do
	begin
    s_s.st.ref_index := 0;
    s_markiert := False;
    endmarkiert^ := False;
    markiert := False;
  end;
  pakmaform.sperre_eingaben := senachlaeufer;
  modalresult := mrIgnore;
end;

procedure Teigenschaftenform.frP2bNachlaeuferWaehlenClick(Sender: TObject);
begin
  with element^ do
  begin
    endposition.st.ref_index := 0;
    s_markiert := False;
    endmarkiert^ := False;
		markiert := False;
  end;
  pakmaform.sperre_eingaben := senachlaeufer;
  modalresult := mrIgnore;
end;

procedure Teigenschaftenform.frP2bRelativZuClick(Sender: TObject);
var
  alt_nicht_update: Boolean;
begin
	frp2.cabsolutalternativeskalierungx.Checked := True;
	frp2.cabsolutalternativeskalierungy.Checked := True;
	frp2.cabsolutxchange(Sender);
	frP2.babsolutElementnamenZeigen.down := False;
	frP2.brelativzuClick(Sender);
	frP2.xabsolut.Caption := {$ifdef usa} 'Link: relative to P1' {$else}' Verbindung: relativ zu P1 '{$endif};
	pceigenschaften.Width := 116 + frP2.xabsolut.Width;
	clientwidth := pceigenschaften.Width + 16;
	if not nicht_update then with element^ do
		begin
			if endposition.st.typ <> absolut then
			begin
				endposition.st.xbez := '[ konstant ]';
				endposition.st.ybez := '[ konstant ]';
				endposition.st.xskaltyp := bereich;
				endposition.st.xskal := '*';
				endposition.st.xgraphbez_x := '*';
				endposition.st.xFenster := ausgabefenster.Bezug_graphx;
				endposition.st.yskaltyp := bereich;
				endposition.st.yskal := '*';
				endposition.st.ygraphbez_x := '*';
				endposition.st.yFenster := ausgabefenster.Bezug_graphy;
				endposition.st.zeiger_auf_x := NIL;
				endposition.st.zeiger_auf_y := NIL;
				endposition.st.ref_pol := false;
			end;
			endposition.st.null_noch_setzen := False;
			endposition.st.typ := absolut;
			endposition.st.ref_index := ausgabefenster.liste.IndexOf(Element);
			endposition.st.ref_punkt := startp;
			endposition.st.zeiger_ref := @startpos;
			endposition.st.null := l2s(startpos);
		end;
	alt_nicht_update := nicht_update;
	nicht_update := True;
	with element^ do
	begin
		frP2.rKartesisch.Checked := not endposition.st.ref_pol;
		frP2.rPolar.Checked := endposition.st.ref_pol;
		frP2.eAbsolutPhiNull.Value := endposition.PhiNull;
		if getitemnr(frP2.cabsolutx, getonlyvarname(endposition.st.xbez)) > 0 then frP2.cabsolutx.Text := GetOnlyVarArray(endposition.st.xbez)
		else frP2.cabsolutx.ItemIndex := 0;
    if getitemnr(frP2.cabsoluty, getonlyvarname(endposition.st.ybez)) > 0 then frP2.cabsoluty.Text := GetOnlyVarArray(endposition.st.ybez)
    else frP2.cabsoluty.ItemIndex := 0;
    frP2.eabsolutfaktorx.Text := strr(endposition.st.f_x, 3);
		frP2.eabsolutfaktory.Text := strr(endposition.st.f_y, 3);
		selectitem(frP2.cabsolutxwie, getonlyvarname(endposition.st.xskal));
		selectitem(frP2.cabsolutywie, getonlyvarname(endposition.st.yskal));
		frP2.cabsolutxin.ItemIndex := maximum(0,getelementgraphbalkenindex(endposition.st.xfenster));
		frP2.cabsolutyin.ItemIndex := maximum(0,getelementgraphbalkenindex(endposition.st.yfenster));
		frP2cabsolutxinchange(self);
		frP2cabsolutyinchange(self);
		selectitem(frP2.cabsolutxgraph, endposition.st.xgraphbez_x + ' -> ' + endposition.st.xgraphbez_y);
		selectitem(frP2.cabsolutygraph, endposition.st.ygraphbez_x + ' -> ' + endposition.st.ygraphbez_y);
		case endposition.st.xskaltyp of
			nicht, bereich: frP2.rabsolutxbereich.Checked := True;
			graph, balken: frP2.rabsolutxin.Checked := True;
			wiey: frP2.rabsolutxwiey.Checked := True;
		end;
		case endposition.st.yskaltyp of
			nicht, bereich: frP2.rabsolutybereich.Checked := True;
			graph, balken: frP2.rabsolutyin.Checked := True;
			wiex: frP2.rabsolutywiex.Checked := True;
		end;
		frP2.babsolutabsnullpunktsetzen.down := not endposition.st.null_noch_setzen and (endposition.st.ref_index = -1);
		if (endposition.st.ref_index <> -1) then
		begin
			frP2.babsolutrelnullpunkt.down := not endposition.st.null_noch_setzen;
//			frP2.babsolutrelnullpunktclick(self);
			frP2.cabsolutrelnullpunkt.ItemIndex := getelementgraphindex(endposition.st.ref_index);
			verbindung_bezug_punkt := endposition.st.ref_punkt;
			verbindung_bezug_index := endposition.st.ref_index;
			frP2cabsolutrelnullpunktchange(self);
			if pelement(ausgabefenster.liste.items[endposition.st.ref_index]).typ = ed_graph then frP2.cabsolutrelnullpunktPunkt.ItemIndex := maximum(0,Integer(endposition.st.ref_punkt) - 1)
			else case endposition.st.ref_punkt of
					startp: frP2.cabsolutrelnullpunktPunkt.ItemIndex := 0;
					endp: if pelement(ausgabefenster.liste.at(endposition.st.ref_index)).typ <> ed_vektor_reihe then frP2.cabsolutrelnullpunktPunkt.ItemIndex := 1
						else frP2.cabsolutrelnullpunktPunkt.ItemIndex := 2;
					reihe_endp: frP2.cabsolutrelnullpunktPunkt.ItemIndex := 1;
				end;
		end
		else
		begin
			frP2.babsolutrelnullpunkt.down := False;
			frP2.babsolutrelnullpunktclick(self);
			frP2.babsolutabsnullpunktsetzen.down := not endposition.st.null_noch_setzen;
			frP2.cabsolutrelnullpunkt.ItemIndex := 0;
			frP2cabsolutrelnullpunktchange(self);
		end;
		if not endposition.st.null_noch_setzen then
		begin
			CheckVersatz(frp2.cabsolutx);
			CheckVersatz(frp2.cabsoluty);
		end
		else
		begin
			CheckFest(frp2.cabsolutx);
			CheckFest(frp2.cabsoluty);
		end;
		frp2.cabsolutxchange(Sender);
		if getitemnr(frP2.cabsolutx, getonlyvarname(endposition.st.xbez)) > 0 then frP2.cabsolutx.Text := GetOnlyVarArray(endposition.st.xbez)
		else frP2.cabsolutx.ItemIndex := 0;
		if getitemnr(frP2.cabsoluty, getonlyvarname(endposition.st.ybez)) > 0 then frP2.cabsoluty.Text := GetOnlyVarArray(endposition.st.ybez)
		else frP2.cabsoluty.ItemIndex := 0;

		frp2.cabsolutalternativeskalierungx.Checked := (frp2.cabsolutx.Text <> cfest) and (frp2.cabsolutx.Text <> cversatz) and (trim(getonlyvarname(frp2.cabsolutx.Text)) <> trim(getonlyvarname(frp2.cabsolutxwie.Text)));
		frp2.cabsolutxwie.Visible := frp2.cabsolutalternativeskalierungx.checked and frp2.cabsolutalternativeskalierungx.visible;
		frp2.cabsolutalternativeskalierungy.Checked := (frp2.cabsoluty.Text <> cfest) and (frp2.cabsoluty.Text <> cversatz) and (trim(getonlyvarname(frp2.cabsoluty.Text)) <> trim(getonlyvarname(frp2.cabsolutywie.Text)));
		frp2.cabsolutywie.Visible := frp2.cabsolutalternativeskalierungy.checked and frp2.cabsolutalternativeskalierungy.visible;
		frp2.cAbsolutXChange(Self);
	end;
	if frp2.cabsolutx.text = cversatz then
	begin
		if element.typ = ed_vektor_reihe then
			frP2.eAbsolutFaktorX.Text := Strr(PVektor_Reihe(Element).Reihe_Endpos.X - PVektor_Reihe(Element).es_s.st.Null.X, 3);
			frP2.eAbsolutFaktorX.Text := Strr(Element.Endpos.X - Element.e_s.st.Null.X, 3);
		endposition.st.f_x := valr(frp2.eabsolutfaktorx.Text);
	end;
	if frp2.cabsoluty.text = cversatz then
	begin
		if element.typ = ed_vektor_reihe then frP2.eAbsolutFaktorY.Text := Strr(PVektor_Reihe(Element).Reihe_Endpos.Y - PVektor_Reihe(Element).es_s.st.Null.Y, 3)
		else frP2.eAbsolutFaktorY.Text := Strr(Element.Endpos.Y - Element.e_s.st.Null.Y, 3);
		endposition.st.f_y := valr(frp2.eabsolutfaktory.Text);
	end;
	element.in_hintergrund_zeichnen := False;
	nicht_update := alt_nicht_update;
	if not nicht_update then zeichne_element;
	frp2.bAbsolutNullpunktLoeschen.visible := False;
end;

procedure Teigenschaftenform.frP1bRelativZuClick(Sender: TObject);
var
	alt_nicht_update: Boolean;
begin
	frp1.cabsolutalternativeskalierungx.Checked := True;
	frp1.cabsolutalternativeskalierungy.Checked := True;	 
	frp1.cabsolutxchange(Sender);
	frP1.babsolutElementnamenZeigen.down := False;
	frP1.brelativzuClick(Sender);
	frP1.xabsolut.Caption := {$ifdef usa}'Link: relative to P2' {$else}' Verbindung: relativ zu P2 '{$endif};
	pceigenschaften.Width := 116 + frP2.xabsolut.Width;
	clientwidth := pceigenschaften.Width + 16;
	if not nicht_update then with element^ do
		begin
			if s_s.st.typ <> absolut then
			begin
				s_s.st.xbez := {$ifdef usa}'[ constant ]' {$else}'[ konstant ]' {$endif};
				s_s.st.ybez := {$ifdef usa}'[ constant ]' {$else}'[ konstant ]' {$endif};
				s_s.st.xskaltyp := bereich;
				s_s.st.xskal := '*';
				s_s.st.xgraphbez_x := '*';
				s_s.st.xFenster := ausgabefenster.Bezug_graphx;
				s_s.st.yskaltyp := bereich;
				s_s.st.yskal := '*';
				s_s.st.ygraphbez_x := '*';
				s_s.st.yFenster := ausgabefenster.Bezug_graphy;
				s_s.st.zeiger_auf_x := NIL;
				s_s.st.zeiger_auf_y := NIL;
				s_s.st.ref_pol := false;
			end;
			s_s.st.null_noch_setzen := False;
			s_s.st.typ := absolut;
			s_s.st.ref_index := ausgabefenster.liste.IndexOf(Element);
			if typ = ed_vektor_reihe then
			begin
				s_s.st.ref_punkt := reihe_endp;
				s_s.st.zeiger_ref := @pvektor_reihe(element).reihe_endpos;
				s_s.st.null := l2s(pvektor_reihe(element).reihe_endpos);
			end
			else
			begin
				s_s.st.ref_punkt := endp;
				s_s.st.zeiger_ref := @endpos;
				s_s.st.null := l2s(endpos);
			end;
		end;
	alt_nicht_update := nicht_update;
	nicht_update := True;
	with element^ do
	begin
		frP1.rKartesisch.Checked := not s_s.st.ref_pol;
		frP1.rPolar.Checked := s_s.st.ref_pol;
		frP1.eAbsolutPhiNull.Value := s_s.PhiNull;
		if getitemnr(frP1.cabsolutx, getonlyvarname(s_s.st.xbez)) > 0 then frP1.cabsolutx.Text := GetOnlyVarArray(s_s.st.xbez)
		else frP1.cabsolutx.ItemIndex := 0;
		if getitemnr(frP1.cabsoluty, getonlyvarname(s_s.st.ybez)) > 0 then frP1.cabsoluty.Text := GetOnlyVarArray(s_s.st.ybez)
		else frP1.cabsoluty.ItemIndex := 0;
		frP1.eabsolutfaktorx.Text := strr(s_s.st.f_x, 3);
		frP1.eabsolutfaktory.Text := strr(s_s.st.f_y, 3);
		selectitem(frP1.cabsolutxwie, getonlyvarname(s_s.st.xskal));
		selectitem(frP1.cabsolutywie, getonlyvarname(s_s.st.yskal));
		frP1.cabsolutxin.ItemIndex := maximum(0,getelementgraphbalkenindex(s_s.st.xfenster));
		frP1.cabsolutyin.ItemIndex := maximum(0,getelementgraphbalkenindex(s_s.st.yfenster));
		frP1cabsolutxinchange(self);
		frP1cabsolutyinchange(self);
		selectitem(frP1.cabsolutxgraph, s_s.st.xgraphbez_x + ' -> ' + s_s.st.xgraphbez_y);
		selectitem(frP1.cabsolutygraph, s_s.st.ygraphbez_x + ' -> ' + s_s.st.ygraphbez_y);
    case s_s.st.xskaltyp of
      nicht, bereich: frP1.rabsolutxbereich.Checked := True;
			graph, balken: frP1.rabsolutxin.Checked := True;
			wiey: frP1.rabsolutxwiey.Checked := True;
		end;
		case s_s.st.yskaltyp of
			nicht, bereich: frP1.rabsolutybereich.Checked := True;
			graph, balken: frP1.rabsolutyin.Checked := True;
			wiex: frP1.rabsolutywiex.Checked := True;
		end;
		frP1.babsolutabsnullpunktsetzen.down := not s_s.st.null_noch_setzen and (s_s.st.ref_index = -1);
		if (s_s.st.ref_index <> -1) then
		begin
			frP1.babsolutrelnullpunkt.down := not s_s.st.null_noch_setzen;
//			frP1.babsolutrelnullpunktclick(self);
			frP1.cabsolutrelnullpunkt.ItemIndex := getelementgraphindex(s_s.st.ref_index);
      verbindung_bezug_punkt := s_s.st.ref_punkt;
      verbindung_bezug_index := s_s.st.ref_index;
      frP1cabsolutrelnullpunktchange(self);
			if pelement(ausgabefenster.liste.items[element.s_s.st.ref_index]).typ = ed_graph then frP1.cabsolutrelnullpunktPunkt.ItemIndex := maximum(0,Integer(s_s.st.ref_punkt) - 1)
      else case s_s.st.ref_punkt of
					startp: frP1.cabsolutrelnullpunktPunkt.ItemIndex := 0;
          endp: if pelement(ausgabefenster.liste.at(element.s_s.st.ref_index)).typ <> ed_vektor_reihe then frP1.cabsolutrelnullpunktPunkt.ItemIndex := 1
						else frP1.cabsolutrelnullpunktPunkt.ItemIndex := 2;
					reihe_endp: frP1.cabsolutrelnullpunktPunkt.ItemIndex := 1;
        end;
    end
    else
    begin
      frP1.babsolutrelnullpunkt.down := False;
      frP1.babsolutrelnullpunktclick(self);
      frP1.babsolutabsnullpunktsetzen.down := not s_s.st.null_noch_setzen;
      frP1.cabsolutrelnullpunkt.ItemIndex := 0;
      frP1cabsolutrelnullpunktchange(self);
    end;
    if not s_s.st.null_noch_setzen then
    begin
			CheckVersatz(frp1.cabsolutx);
			CheckVersatz(frp1.cabsoluty);
		end
		else
		begin
			CheckFest(frp1.cabsolutx);
			CheckFest(frp1.cabsoluty);
		end;
		frp1.cabsolutxchange(Sender);
		if getitemnr(frP1.cabsolutx, getonlyvarname(s_s.st.xbez)) > 0 then frP1.cabsolutx.Text := GetOnlyVarArray(s_s.st.xbez)
		else frP1.cabsolutx.ItemIndex := 0;
		if getitemnr(frP1.cabsoluty, getonlyvarname(s_s.st.ybez)) > 0 then frP1.cabsoluty.Text := GetOnlyVarArray(s_s.st.ybez)
		else frP1.cabsoluty.ItemIndex := 0;

		frp1.cabsolutalternativeskalierungx.Checked := (frp1.cabsolutx.Text <> cfest) and (frp1.cabsolutx.Text <> cversatz) and (trim(getonlyvarname(frp1.cabsolutx.Text)) <> trim(getonlyvarname(frp1.cabsolutxwie.Text)));
		frp1.cabsolutxwie.Visible := frp1.cabsolutalternativeskalierungx.checked and frp1.cabsolutalternativeskalierungx.visible;
		frp1.cabsolutalternativeskalierungy.Checked := (frp1.cabsoluty.Text <> cfest) and (frp1.cabsoluty.Text <> cversatz) and (trim(getonlyvarname(frp1.cabsoluty.Text)) <> trim(getonlyvarname(frp1.cabsolutywie.Text)));
		frp1.cabsolutywie.Visible := frp1.cabsolutalternativeskalierungy.checked and frp1.cabsolutalternativeskalierungy.visible;
		frp1.cAbsolutXChange(Self);
	end;
	if frp1.cabsolutx.text = cversatz then
	begin
		frP1.eAbsolutFaktorX.Text := Strr(Element.Startpos.X - Element.s_s.st.Null.X, 3);
		element.s_s.st.f_x := valr(frP1.eabsolutfaktorx.Text);
	end;
	if frp1.cabsoluty.text = cversatz then
	begin
		frP1.eAbsolutFaktorY.Text := Strr(Element.Startpos.Y - Element.s_s.st.Null.Y, 3);
		element.s_s.st.f_y := valr(frP1.eabsolutfaktory.Text);
	end;
	element.in_hintergrund_zeichnen := False;
	nicht_update := alt_nicht_update;
	if not nicht_update then zeichne_element;
	frp1.bAbsolutNullpunktLoeschen.visible := False;
end;

procedure Teigenschaftenform.frP1cAbsolutAlternativeSkalierungXClick(
  Sender: TObject);
begin
	if not nicht_update then frP1.cAbsolutAlternativeSkalierungXClick(Sender);
  if not frp1.cAbsolutAlternativeSkalierungX.checked then frp1cabsolutxchange(self);
end;

procedure Teigenschaftenform.frP1cAbsolutAlternativeSkalierungYClick(
  Sender: TObject);
begin
  if not nicht_update then frP1.cAbsolutAlternativeSkalierungYClick(Sender);
  if not frp1.cAbsolutAlternativeSkalierungy.checked then frp1cabsolutxchange(self);
end;

procedure Teigenschaftenform.frP2cAbsolutAlternativeSkalierungXClick(
	Sender: TObject);
begin
	if not nicht_update then frP2.cAbsolutAlternativeSkalierungXClick(Sender);
	if not frp2.cAbsolutAlternativeSkalierungX.checked then frp2cabsolutxchange(self);
end;

procedure Teigenschaftenform.frP2cAbsolutAlternativeSkalierungYClick(
	Sender: TObject);
begin
	if not nicht_update then frP2.cAbsolutAlternativeSkalierungYClick(Sender);
	if not frp2.cAbsolutAlternativeSkalierungy.checked then frp2cabsolutxchange(self);
end;

procedure Teigenschaftenform.frP1rKartesischClick(Sender: TObject);
begin
	frP1.rKartesischClick(Self);
	frP1cAbsolutXChange(Self);
end;

procedure Teigenschaftenform.frP2rKartesischClick(Sender: TObject);
begin
	frP2.rKartesischClick(Self);
	frP2cAbsolutXChange(Self);
end;

procedure Teigenschaftenform.tsSkalaShow(Sender: TObject);
begin
	pceigenschaften.Width := 473;
	clientwidth := pceigenschaften.Width + 16;
	pceigenschaften.Height := 205;
	clientheight := pceigenschaften.Height + 76;
end;

procedure Teigenschaftenform.cSkalaReferenzNameChange(Sender: TObject);
var 
	alt_nicht_update, temp_s_markiert, temp_e_markiert: Boolean;
begin
	alt_nicht_update := nicht_update;
	nicht_update := True;
	cSkalaReferenzpunkt.Clear;
	if cSkalaReferenzName.ItemIndex = 0 then Skala_Index := -1
	else
	begin
		Skala_Index := getelementnr(cSkalaReferenzName.ItemIndex - 1);
		case pelement(ausgabefenster.liste.items[Skala_Index]).typ of
			ed_text, ed_bitmap, ed_benutzer_bitmap, ed_video: cSkalaReferenzpunkt.items.add('P1');
			ed_zlinie, ed_zrechteck, ed_dreieck, ed_vektor, ed_feder, ed_skala, ed_widerstandkette, ed_kreis, ed_pfeil, ed_pfeilNeu, ed_uhr:
			begin
				cSkalaReferenzpunkt.items.add('P1');
				cSkalaReferenzpunkt.items.add('P2');
			end;
			ed_vektor_reihe:
			begin
				cSkalaReferenzpunkt.items.add('P1');
				cSkalaReferenzpunkt.items.add('P2');
				cSkalaReferenzpunkt.items.add('P3');
			end;
		end;
	end;
	cSkalaReferenzpunkt.ItemIndex := 0;
	cSkalaReferenzPunkt.visible := cSkalaReferenzpunkt.items.Count > 0;
	eSkalaStrichAbstandChange(Self);
	cSkalaReferenzPunkt.visible := cSkalaReferenzName.ItemIndex > 0;
	xSkalaRichtung.Visible := cSkalaReferenzName.ItemIndex > 0;
	rSkalaXR.visible := cSkalaReferenzName.ItemIndex > 0;
	rSkalaYP.visible := cSkalaReferenzName.ItemIndex > 0;
	cSkalaAutomatischeUnterteilung.visible := cSkalaReferenzName.ItemIndex > 0;
	xSkalaOptionen.visible := cSkalaReferenzName.ItemIndex > 0;	
	lSkalaStrichAbstand.visible := cSkalaReferenzName.ItemIndex > 0;
	eSkalaStrichAbstand.visible := cSkalaReferenzName.ItemIndex > 0;
	xSkalaEinheitPosition.visible := cSkalaReferenzName.ItemIndex > 0;
	rSkalaObenLinks.visible := cSkalaReferenzName.ItemIndex > 0;
	rSkalaUntenRechts.visible := cSkalaReferenzName.ItemIndex > 0;
	nicht_update := alt_nicht_update;
	cSkalaReferenzPunktChange(self);
end;

procedure Teigenschaftenform.eSkalaStrichAbstandChange(Sender: TObject);
begin
	if not nicht_update then with PSkala(element)^ do
	begin
		if cSkalaReferenzName.ItemIndex = 0 then ReferenzName := '' else ReferenzName := cSkalaReferenzName.Text;
		case cSkalaReferenzPunkt.ItemIndex of
			0: ReferenzPunkt := StartP;
			1: if pelement(ausgabefenster.liste.at(Skala_Index)).typ <> ed_vektor_reihe then ReferenzPunkt := EndP
				else ReferenzPunkt := Reihe_EndP;
			2: ReferenzPunkt := EndP;
		end;
		RichtungX := rSkalaXR.Checked;
		if cSkalaAutomatischeUnterteilung.Checked then StrichAbstand := 0 else StrichAbstand := valr(eSkalaStrichAbstand.Text);
		EinheitPositionObenLinks := rSkalaObenLinks.Checked;
		NullZeichnen := cSkalaNullZeichnen.Checked;
		UnterteilungMehrZeichnen := cSkalaUnterteilungMehrZeichnen.Checked;
		BerechneSkala;
		zeichne_element;
	end;
end;

procedure Teigenschaftenform.cSkalaReferenzPunktChange(Sender: TObject);
begin
	case cSkalaReferenzPunkt.ItemIndex of
		0: SetzeSkalaPunkt(pelement(ausgabefenster.liste.items[Skala_Index]).s_s.st);
		1: if pelement(ausgabefenster.liste.at(Skala_Index)).typ <> ed_vektor_reihe then SetzeSkalaPunkt(pelement(ausgabefenster.liste.items[Skala_Index]).e_s.st)
			else SetzeSkalaPunkt(pvektor_reihe(ausgabefenster.liste.items[Skala_Index]).es_s.st);
		2: SetzeSkalaPunkt(pelement(ausgabefenster.liste.items[Skala_Index]).e_s.st);
	end;
	eSkalaStrichAbstandChange(Self);
end;

procedure TEigenschaftenForm.SetzeSkalaPunkt(Punkt: TPos_Struct);
begin
	if Punkt.Ref_Pol then
	begin
		xSkalaRichtung.Caption := ' &Koordinate (polar): ';
		rSkalaXR.Caption := 'r';
		rSkalaYP.Caption := 'p';
		rSkalaXR.Checked := True;
		xSkalaRichtung.Visible := False;
		rSkalaXR.visible := False;
		rSkalaYP.visible := False;
	end
	else
	begin
		xSkalaRichtung.Caption := ' &Koordinate (kartesisch): ';
		rSkalaXR.Caption := 'x';
		rSkalaYP.Caption := 'y';
		xSkalaRichtung.Visible := True;
		rSkalaXR.visible := True;
		rSkalaYP.visible := True;
	end;
	if Punkt.Typ <> Absolut then
	begin
		lSkalaReferenzPunkt.Font.Color := clRed;
		SkalaOK := False;
		xSkalaRichtung.Visible := False;
		rSkalaXR.visible := False;
		rSkalaYP.visible := False;
		cSkalaAutomatischeUnterteilung.visible := False;
		xSkalaOptionen.visible := False;
		lSkalaStrichAbstand.visible := False;
		eSkalaStrichAbstand.visible := False;
		xSkalaEinheitPosition.visible := False;
		rSkalaObenLinks.visible := False;
		rSkalaUntenRechts.visible := False;
	end
	else
	begin
		lSkalaReferenzPunkt.Font.Color := clBlack;
		SkalaOK := True;
		cSkalaAutomatischeUnterteilung.visible := True;
		xSkalaOptionen.visible := True;
		lSkalaStrichAbstand.visible := not cSkalaAutomatischeUnterteilung.Checked;
		eSkalaStrichAbstand.visible := not cSkalaAutomatischeUnterteilung.Checked;
		xSkalaEinheitPosition.visible := True;
		rSkalaObenLinks.visible := True;
		rSkalaUntenRechts.visible := True;
	end;
	eNameChange(Self);
end;

procedure Teigenschaftenform.frP1cAbsolutXEditChange(Sender: TObject);
begin
	if (frp1.cabsolutx.text <> cfest) and (frp1.cabsolutx.text <> cversatz) then
		if valr(frp1.eAbsolutFaktorX.Text) = 0 then frp1.eAbsolutFaktorX.Text := '1.000';
	if frp1.cabsolutx.text = cversatz then frP1.eAbsolutFaktorX.Text := Strr(Element.Startpos.X - Element.s_s.st.Null.X, 3);
	frp1cabsolutxchange(self);
end;

procedure Teigenschaftenform.frP1cAbsolutYEditChange(Sender: TObject);
begin
	if (frp1.cabsoluty.text <> cfest) and (frp1.cabsoluty.text <> cversatz) then
		if valr(frp1.eAbsolutFaktorY.Text) = 0 then frp1.eAbsolutFaktorY.Text := '1.000';
	if frp1.cabsoluty.text = cversatz then frP1.eAbsolutFaktorY.Text := Strr(Element.Startpos.Y - Element.s_s.st.Null.Y, 3);
	frp1cabsolutxchange(self);
end;

procedure Teigenschaftenform.frP2cAbsolutXEditChange(Sender: TObject);
begin
	if (frp2.cabsolutx.text <> cfest) and (frp2.cabsolutx.text <> cversatz) then
		if valr(frp2.eAbsolutFaktorX.Text) = 0 then frp2.eAbsolutFaktorX.Text := '1.000';
	if frp2.cabsolutx.text = cversatz then
		if element.typ = ed_vektor_reihe then frP2.eAbsolutFaktorX.Text := Strr(PVektor_Reihe(Element).Reihe_Endpos.X - PVektor_Reihe(Element).es_s.st.Null.X, 3)
		else frP2.eAbsolutFaktorX.Text := Strr(Element.Endpos.X - Element.e_s.st.Null.X, 3);
	frp2cabsolutxchange(self);
end;

procedure Teigenschaftenform.frP2cAbsolutYEditChange(Sender: TObject);
begin
	if (frp2.cabsoluty.text <> cfest) and (frp2.cabsoluty.text <> cversatz) then
		if valr(frp2.eAbsolutFaktorY.Text) = 0 then frp2.eAbsolutFaktorY.Text := '1.000';
	if frp2.cabsoluty.text = cversatz then
		if element.typ = ed_vektor_reihe then frP2.eAbsolutFaktorY.Text := Strr(PVektor_Reihe(Element).Reihe_Endpos.Y - PVektor_Reihe(Element).es_s.st.Null.Y, 3)
		else frP2.eAbsolutFaktorY.Text := Strr(Element.Endpos.Y - Element.e_s.st.Null.Y, 3);
	frp2cabsolutxchange(self);
end;

procedure Teigenschaftenform.cSkalaAutomatischeUnterteilungClick(
  Sender: TObject);
begin
	lSkalaStrichAbstand.visible := not cSkalaAutomatischeUnterteilung.Checked;
	eSkalaStrichAbstand.visible := not cSkalaAutomatischeUnterteilung.Checked;
	eSkalaStrichAbstandChange(Self);
end;

procedure Teigenschaftenform.bSkalaWaehlenClick(Sender: TObject);
begin
	with element^ do
	begin
		s_markiert := False;
		endmarkiert^ := False;
		markiert := False;
	end;
	pakmaform.sperre_eingaben := seSkalaReferenz;
	modalresult := mrIgnore;
end;

procedure Teigenschaftenform.babbruchClick(Sender: TObject);
var Zaehler1: Integer;
begin
	for Zaehler1 := 0 to Ausgabefenster.Liste.Count - 1 do if (PElement(Ausgabefenster.Liste.Items[Zaehler1]).Typ = ed_Skala) and (PSkala(Ausgabefenster.Liste.Items[Zaehler1]).ReferenzName = Element.Name) then
		PSkala(Ausgabefenster.Liste.Items[Zaehler1]).ReferenzName := Element.AltName;
end;

procedure Teigenschaftenform.CheckVersatz(ComboBox: TComboBox);
var Temp: String;
begin
	if ComboBox.Text = cFest then Temp := cVersatz else Temp := ComboBox.Text;
	ComboBox.items[0] := cVersatz;
	ComboBox.Text := Temp;
end;

procedure Teigenschaftenform.CheckFest(ComboBox: TComboBox);
var Temp: String;
begin
	if ComboBox.Text = cVersatz then Temp := cFest else Temp := ComboBox.Text;
	ComboBox.items[0] := cFest;
	ComboBox.Text := Temp;
end;

procedure Teigenschaftenform.tsVideoShow(Sender: TObject);
begin
	pceigenschaften.Width := 346;
	clientwidth := pceigenschaften.Width + 16;
	pceigenschaften.Height := 168;
	clientheight := pceigenschaften.Height + 76;
end;

procedure Teigenschaftenform.bVideoZuweisenClick(Sender: TObject);
var alt_VideoDatei: String;
begin
	bPlay.Down := False;
	bPlayClick(Self);
	if PVideo(Element).VideoDatei <> '' then
	begin
		Videoladendialog.InitialDir := PVideo(Element).VideoDatei;
		Videoladendialog.FileName := GetNameFromFile(PVideo(Element).VideoDatei);
	end
	else
	begin
		Videoladendialog.InitialDir := pakmaform.lade_dir;
		Videoladendialog.FileName := '*.avi';
	end;
	Videoladendialog.FilterIndex := 2;
	if Videoladendialog.Execute then
	begin
		Nicht_Update := True;
		alt_VideoDatei := '';
		alt_VideoDatei := PVideo(Element).VideoDatei;
		if pos('.', Videoladendialog.filename) = 0 then Videoladendialog.filename := Videoladendialog.filename + '.avi';
		PVideo(Element).VideoDatei := Videoladendialog.FileName;
		if not PVideo(Element).ErstelleVideo then
		begin
			MessageDlg('Die Datei "' + Videoladendialog.filename + '" ist kein gültiges AVI-Video!', mtError, [mbOK], 0);
			if alt_VideoDatei <> '' then
			begin
				PVideo(Element).VideoDatei := alt_VideoDatei;
				PVideo(Element).ErstelleVideo;
				PVideo(Element).cVideo.Seek(Round(PVideo(Element).VideoCounter));
			end
			else PVideo(Element).cVideo.Stop;
			bVideoZuweisenClick(Self);
		end
		else
		begin
			if (StrPas(Pakmaform.ProjektFullFileName) <> '') and not FileExists(GetDirFromFile(StrPas(Pakmaform.ProjektFullFileName)) + '\' + GetNameFromFile(Videoladendialog.filename)) then
				if MessageDlg('Soll das zugewiesene Video "' + GetNameFromFile(Videoladendialog.filename) + '" in das Verzeichnis des aktuellen Projekts ("' +
					GetDirFromFile(StrPas(Pakmaform.ProjektFullFileName)) + '") kopiert werden?', mtConfirmation, [mbYes, mbNo], 0) = mrYes then
				begin
					Screen.Cursor := crHourGlass;
					Datei_Kopieren(Videoladendialog.filename, GetDirFromFile(StrPas(Pakmaform.ProjektFullFileName)) + '\' + GetNameFromFile(Videoladendialog.filename));
					PVideo(Element).VideoDatei := GetDirFromFile(StrPas(Pakmaform.ProjektFullFileName)) + '\' + GetNameFromFile(Videoladendialog.filename);
					Screen.Cursor := crDefault;
				end;
			lVideo.Caption := 'Dateiname: ' + GetNameFromFile(Videoladendialog.filename);
			PVideo(Element).VideoCounter := 0;
			PVideo(Element).cVideo.Seek(0);
			lFPS.Enabled := True;
			lFPS.Caption := Stri(Round(1000 / PVideo(Element).cVideo.Delay)) + ' Frames pro Sek.';
			lFrames.Enabled := True;
			lFrames.Caption := Stri(PVideo(Element).cVideo.FrameCount) + ' Frames; ' + Strr((PVideo(Element).cVideo.FrameCount - 1) * PVideo(Element).cVideo.Delay / 1000, 2) + 's';
			lFrame.Enabled := True;
			lFrame.Caption := 'Frame ' + Stri(Round(PVideo(Element).VideoCounter)) + '; ' + Strr(PVideo(Element).VideoCounter * PVideo(Element).cVideo.Delay / 1000, 2) + 's';
			tbVideoCounter.Enabled := True;
			tbVideoCounter.Position := 0;
			bPlay.Enabled := True;
			bStepZurueck.Enabled := False;
			bStepVor.Enabled := PVideo(Element).VideoCounter < PVideo(Element).cVideo.FrameCount - 1;
			bRewind.Enabled := False;
			eVideoStartFrame.MaxValue := PVideo(Element).cVideo.FrameCount - 1;
			eVideoStartFrame.Value := 0;
			eVideoStartFrame.Enabled := True;
			bVideoStartFrameUebernehmen.Enabled := True;
			cVideoOriginalgroesse.enabled := True;
			cVideoOriginalgroesse.Checked := True;
			eVideoBreite.Value := PVideo(Element).cVideo.Width;
			eVideoHoehe.Value := PVideo(Element).cVideo.Height;
			Nicht_Update := False;
		end;
		zeichne_element;
	end;
end;

procedure Teigenschaftenform.cVideoOriginalgroesseClick(Sender: TObject);
begin
	lVideoBreite.Enabled := not cVideoOriginalgroesse.Checked;
	eVideoBreite.Enabled := not cVideoOriginalgroesse.Checked;
	lVideoHoehe.Enabled := not cVideoOriginalgroesse.Checked;
	eVideoHoehe.Enabled := not cVideoOriginalgroesse.Checked;
	if not Nicht_Update then
	begin
		bPlay.Down := False;
		bPlayClick(Self);
		PVideo(Element).StartFrame := eVideoStartFrame.Value;
		PVideo(Element).VideoOriginalgroesse := cVideoOriginalgroesse.Checked;
		PVideo(Element).Video_Breite := eVideoBreite.Value;
		PVideo(Element).Video_Hoehe := eVideoHoehe.Value;
		PVideo(Element).ErstelleVideo;
		eVideoBreite.Value := PVideo(Element).cVideo.Width;
		eVideoHoehe.Value := PVideo(Element).cVideo.Height;
		zeichne_element;
	end;
end;

procedure Teigenschaftenform.bPlayClick(Sender: TObject);
begin
	if bPlay.Down then
	begin
		if PVideo(Element).VideoCounter >= PVideo(Element).cVideo.FrameCount - 1 then PVideo(Element).VideoCounter := 0;
		VideoTimer.Interval := PVideo(Element).cVideo.Delay;
		VideoTimer.Enabled := True;
		PVideo(Element).cVideo.Play(Round(PVideo(Element).VideoCounter), PVideo(Element).cVideo.FrameCount - 1, 1);
	end
	else
	begin
		VideoTimer.Enabled := False;
		PVideo(Element).cVideo.Stop;
	end;
end;

procedure Teigenschaftenform.bStepZurueckClick(Sender: TObject);
begin
	bStepZurueck.Down := False;
	bPlay.Down := False;
	bPlayClick(Self);
	PVideo(Element).VideoCounter := PVideo(Element).VideoCounter - 1;
	lFrame.Caption := 'Frame ' + Stri(Round(PVideo(Element).VideoCounter)) + '; ' + Strr(PVideo(Element).VideoCounter * PVideo(Element).cVideo.Delay / 1000, 2) + 's';
	Nicht_Update := True;
	tbVideoCounter.Position := Round(100 / PVideo(Element).cVideo.FrameCount * PVideo(Element).VideoCounter);
	Nicht_Update := False;
	bStepzurueck.Enabled := PVideo(Element).VideoCounter > 0;
	bStepVor.Enabled := PVideo(Element).VideoCounter < PVideo(Element).cVideo.FrameCount - 1;
	bRewind.Enabled := PVideo(Element).VideoCounter <> 0;
	PVideo(Element).cVideo.Seek(Round(PVideo(Element).VideoCounter));
	zeichne_element;
end;

procedure Teigenschaftenform.bStepVorClick(Sender: TObject);
begin
	bStepVor.Down := False;
	bPlay.Down := False;
	bPlayClick(Self);
	PVideo(Element).VideoCounter := PVideo(Element).VideoCounter + 1;
	lFrame.Caption := 'Frame ' + Stri(Round(PVideo(Element).VideoCounter)) + '; ' + Strr(PVideo(Element).VideoCounter * PVideo(Element).cVideo.Delay / 1000, 2) + 's';
	Nicht_Update := True;
	tbVideoCounter.Position := Round(100 / PVideo(Element).cVideo.FrameCount * PVideo(Element).VideoCounter);
	Nicht_Update := False;
	bStepzurueck.Enabled := PVideo(Element).VideoCounter > 0;
	bStepVor.Enabled := PVideo(Element).VideoCounter < PVideo(Element).cVideo.FrameCount - 1;
	bRewind.Enabled := PVideo(Element).VideoCounter <> 0;
	PVideo(Element).cVideo.Seek(Round(PVideo(Element).VideoCounter));
	zeichne_element;
end;

procedure Teigenschaftenform.bRewindClick(Sender: TObject);
begin
	bRewind.Down := False;
	bPlay.Down := False;
	bPlayClick(Self);
	PVideo(Element).VideoCounter := 0;
	lFrame.Caption := 'Frame ' + Stri(Round(PVideo(Element).VideoCounter)) + '; ' + Strr(PVideo(Element).VideoCounter * PVideo(Element).cVideo.Delay / 1000, 2) + 's';
	Nicht_Update := True;
	tbVideoCounter.Position := 0;
	Nicht_Update := False;
	bStepzurueck.Enabled := PVideo(Element).VideoCounter > 0;
	bStepVor.Enabled := PVideo(Element).VideoCounter < PVideo(Element).cVideo.FrameCount - 1;
	bRewind.Enabled := PVideo(Element).VideoCounter <> 0;
	PVideo(Element).cVideo.Seek(0);
	zeichne_element;
end;

procedure Teigenschaftenform.VideoTimerTimer(Sender: TObject);
begin
	PVideo(Element).VideoCounter := PVideo(Element).cVideo.Position;
	lFrame.Caption := 'Frame ' + Stri(Round(PVideo(Element).VideoCounter)) + '; ' + Strr(PVideo(Element).VideoCounter * PVideo(Element).cVideo.Delay / 1000, 2) + 's';
	Nicht_Update := True;
	tbVideoCounter.Position := Round(100 / PVideo(Element).cVideo.FrameCount * PVideo(Element).VideoCounter);
	Nicht_Update := False;
	if PVideo(Element).VideoCounter >= PVideo(Element).cVideo.FrameCount - 1 then
	begin
		bPlay.Down := False;
		bPlayClick(Self);
	end;
	bStepzurueck.Enabled := PVideo(Element).VideoCounter > 0;
	bStepVor.Enabled := PVideo(Element).VideoCounter < PVideo(Element).cVideo.FrameCount - 1;
	bRewind.Enabled := PVideo(Element).VideoCounter <> 0;
	zeichne_element;
end;

procedure Teigenschaftenform.tbVideoCounterChange(Sender: TObject);
begin
	if not Nicht_Update then
	begin
		bPlay.Down := False;
		bPlayClick(Self);
		PVideo(Element).VideoCounter := Minimum(Round(PVideo(Element).cVideo.FrameCount / 100 * tbVideoCounter.Position), PVideo(Element).cVideo.FrameCount - 1);
		lFrame.Caption := 'Frame ' + Stri(Round(PVideo(Element).VideoCounter)) + '; ' + Strr(PVideo(Element).VideoCounter * PVideo(Element).cVideo.Delay / 1000, 2) + 's';
		bStepzurueck.Enabled := PVideo(Element).VideoCounter > 0;
		bStepVor.Enabled := PVideo(Element).VideoCounter < PVideo(Element).cVideo.FrameCount - 1;
		bRewind.Enabled := PVideo(Element).VideoCounter <> 0;
		PVideo(Element).cVideo.Seek(Round(PVideo(Element).VideoCounter));
		zeichne_element;
	end;
end;

procedure Teigenschaftenform.bVideoStartFrameUebernehmenClick(
  Sender: TObject);
begin
	eVideoStartFrame.Value := Round(PVideo(Element).VideoCounter);
	cVideoOriginalgroesseClick(Self);
end;

procedure Teigenschaftenform.tsBreitpfeilNeuShow(Sender: TObject);
begin
	pceigenschaften.Width := 268;
	clientwidth := pceigenschaften.Width + 16;
	pceigenschaften.Height := 136;
	clientheight := pceigenschaften.Height + 76;
end;

procedure Teigenschaftenform.cBreitpfeilNeuBreiteChange(Sender: TObject);
begin
	if not nicht_update then with ppfeilNeu(element)^ do
	begin
		eBreitpfeilNeuEditierbreite.Value := maximum(eBreitpfeilNeuEditierbreite.MinValue, minimum(eBreitpfeilNeuEditierbreite.MaxValue, eBreitpfeilNeuEditierbreite.Value));
		eBreitpfeilNeuLaenge.Value := maximum(eBreitpfeilNeuLaenge.MinValue, minimum(eBreitpfeilNeuLaenge.MaxValue, eBreitpfeilNeuLaenge.Value));
		breite.Name := trim(cBreitpfeilNeuBreite.Text);
		breite_f := valr(eBreitpfeilNeuFaktorBreite.Text);
		editierbreite := eBreitpfeilNeuEditierbreite.Value;
		alter_wert := editierbreite;
		FesteLaenge := cBreitpfeilNeuLaenge.Checked;
		laenge := eBreitpfeilNeuLaenge.Value;
		dreh_mitte := rBreitpfeilNeuDrehungMitte.Checked;
		zeichne_element;
		Element.Skalierung_festlegen;
		Element.AktualisiereSkalen(AusgabeFenster.Liste);
	end;
end;

end.
