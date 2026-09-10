unit frpktver;

interface

uses
  Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
  ColorGrd, StdCtrls, Buttons, ExtCtrls, msutils, Spin;

type
  TfrPunktverbindung = class(TFrame)
    Bevel1: TBevel;
    xFixiert: TGroupBox;
    xrelativ: TGroupBox;
    xabsolut: TGroupBox;
    xnachlaeufer: TGroupBox;
    brelativ: TSpeedButton;
    babsolut: TSpeedButton;
    bfixiert: TSpeedButton;
    bkonstanteform: TSpeedButton;
    bnachlaeufer: TSpeedButton;
    Label2: TLabel;
		lRelativFaktorDy: TLabel;
		Label4: TLabel;
    lRelativFaktorDx: TLabel;
    cRelativDx: TComboBox;
    eRelativFaktorDx: TEdit;
    cRelativDy: TComboBox;
    eRelativFaktorDy: TEdit;
    Bevel2: TBevel;
    cNachlaeuferElement: TComboBox;
    cNachlaeuferPunkt: TComboBox;
    Label6: TLabel;
    Label7: TLabel;
    bNachlaeuferElementnamenZeigen: TSpeedButton;
    Bevel3: TBevel;
    lx: TLabel;
    labsolutfaktorx: TLabel;
    ly: TLabel;
    labsolutfaktory: TLabel;
    Bevel4: TBevel;
    cAbsolutX: TComboBox;
    eAbsolutFaktorX: TEdit;
    cAbsolutY: TComboBox;
    eAbsolutFaktorY: TEdit;
    pX: TPanel;
    rAbsolutXBereich: TRadioButton;
    rAbsolutXIn: TRadioButton;
    cAbsolutXIn: TComboBox;
    rAbsolutXWieY: TRadioButton;
    pY: TPanel;
    rAbsolutYBereich: TRadioButton;
    bAbsolutAbsNullpunktSetzen: TSpeedButton;
    bAbsolutElementnamenZeigen: TSpeedButton;
    Bevel5: TBevel;
    bevelAbsolut1: TBevel;
    cAbsolutXWie: TComboBox;
    cAbsolutYWie: TComboBox;
    bAbsolutNullpunktLoeschen: TSpeedButton;
    cAbsolutRelNullpunkt: TComboBox;
    lAbsolutRelNullpunktPunkt: TLabel;
    cAbsolutRelNullpunktPunkt: TComboBox;
    bAbsolutRelNullpunkt: TSpeedButton;
    bevelAbsolut2: TBevel;
    labsolutrelnullpunkt: TLabel;
    cAbsolutXGraph: TComboBox;
    lAbsolutXGraph: TLabel;
    rAbsolutYIn: TRadioButton;
    cAbsolutYIn: TComboBox;
    lAbsolutYGraph: TLabel;
		cAbsolutYGraph: TComboBox;
    rAbsolutYWieX: TRadioButton;
    cFixiertBildhintergrund: TCheckBox;
    lFixiertBildhintergrund: TLabel;
    xKonstanteForm: TGroupBox;
    Label3: TLabel;
    bAbsolutWaehlen: TSpeedButton;
    bNachlaeuferWaehlen: TSpeedButton;
    bRelativZu: TSpeedButton;
    cAbsolutAlternativeSkalierungX: TCheckBox;
    lAbsolutAlternativeSkalierungX: TLabel;
    cAbsolutAlternativeSkalierungY: TCheckBox;
    lAbsolutAlternativeSkalierungY: TLabel;
    Bevel6: TBevel;
    rKartesisch: TRadioButton;
    rPolar: TRadioButton;
    Label1: TLabel;
    eAbsolutPhiNull: TSpinEdit;
    lAbsolutPhiNull: TLabel;
    procedure bfixiertClick(Sender: TObject);
    procedure bkonstanteformClick(Sender: TObject);
    procedure brelativClick(Sender: TObject);
    procedure babsolutClick(Sender: TObject);
    procedure bnachlaeuferClick(Sender: TObject);
    procedure eRelativFaktorDxKeyPress(Sender: TObject; var Key: Char);
    procedure rAbsolutXWieYClick(Sender: TObject);
    procedure rAbsolutYWieXClick(Sender: TObject);
    procedure cAbsolutXInChange(Sender: TObject);
		procedure cAbsolutYInChange(Sender: TObject);
    procedure bAbsolutRelNullpunktClick(Sender: TObject);
    procedure bAbsolutAbsNullpunktSetzenClick(Sender: TObject);
    procedure bAbsolutNullpunktLoeschenClick(Sender: TObject);
    procedure cAbsolutXChange(Sender: TObject);
    procedure cRelativDxChange(Sender: TObject);
    procedure bAbsolutWaehlenClick(Sender: TObject);
    procedure bRelativZuClick(Sender: TObject);
    procedure cAbsolutAlternativeSkalierungXClick(Sender: TObject);
    procedure cAbsolutAlternativeSkalierungYClick(Sender: TObject);
    procedure lAbsolutAlternativeSkalierungXClick(Sender: TObject);
    procedure lAbsolutAlternativeSkalierungYClick(Sender: TObject);
    procedure rKartesischClick(Sender: TObject);
  private
    { Private-Deklarationen }
  public
    { Public-Deklarationen }
  end;

implementation

uses pakmain, elemente;

{$R *.DFM}

procedure TfrPunktverbindung.bfixiertClick(Sender: TObject);
begin
  bfixiert.down := True;
	xrelativ.Visible := False;
  xabsolut.Visible := False;
  xnachlaeufer.Visible := False;
  xkonstanteform.Visible := False;
  xfixiert.Visible := True;
end;

procedure TfrPunktverbindung.brelativClick(Sender: TObject);
begin
  brelativ.down := True;
  xfixiert.Visible := False;
  xabsolut.Visible := False;
  xnachlaeufer.Visible := False;
  xkonstanteform.Visible := False;
  xrelativ.Visible := True;
end;

procedure TfrPunktverbindung.babsolutClick(Sender: TObject);
begin
  babsolut.down := True;
  xfixiert.Visible := False;
  xrelativ.Visible := False;
  xnachlaeufer.Visible := False;
  xkonstanteform.Visible := False;
  xabsolut.Visible := True;
  bAbsolutNullpunktLoeschen.Visible := True;
  bAbsolutNullpunktLoeschen.Visible := True;
  bevelAbsolut1.Visible := True;
	bAbsolutAbsNullpunktSetzen.Visible := True;
	bAbsolutRelNullpunkt.Visible := True;
  bevelAbsolut2.Visible := True;
  lAbsolutRelNullpunkt.Visible := True;
  cAbsolutRelNullpunkt.Visible := True;
  bAbsolutWaehlen.Visible := True;
  lAbsolutRelNullpunktPunkt.Visible := True;
  cAbsolutRelNullpunktPunkt.Visible := True;
end;

procedure TfrPunktverbindung.bkonstanteformClick(Sender: TObject);
begin
  bkonstanteform.down := True;
  xfixiert.Visible := False;
  xrelativ.Visible := False;
  xabsolut.Visible := False;
  xnachlaeufer.Visible := False;
  xkonstanteform.Visible := True;
end;

procedure TfrPunktverbindung.bnachlaeuferClick(Sender: TObject);
begin
  bnachlaeufer.down := True;
  xfixiert.Visible := False;
  xrelativ.Visible := False;
  xabsolut.Visible := False;
  xkonstanteform.Visible := False;
  xnachlaeufer.Visible := True;
end;

procedure TfrPunktverbindung.eRelativFaktorDxKeyPress(Sender: TObject;
  var Key: Char);
begin
  if not (key in ['0'..'9', '+', '-']) then
  begin
    if (key = ',') or (key = '.') then key := '.'
    else if Ord(key) <> 8 then key := chr(0);
  end;
end;

procedure TfrPunktverbindung.rAbsolutXWieYClick(Sender: TObject);
begin
  rAbsolutYWieX.visible := not rAbsolutXWieY.Checked;
end;

procedure TfrPunktverbindung.rAbsolutYWieXClick(Sender: TObject);
begin
  rAbsolutXWieY.visible := not rAbsolutYWieX.Checked;
end;

procedure TfrPunktverbindung.cAbsolutXInChange(Sender: TObject);
begin
  rabsolutxin.Checked := True;
end;

procedure TfrPunktverbindung.cAbsolutYInChange(Sender: TObject);
begin
  rabsolutyin.Checked := True;
end;

procedure TfrPunktverbindung.bAbsolutRelNullpunktClick(Sender: TObject);
begin
  babsolutabsnullpunktsetzen.down := False;
	labsolutrelnullpunkt.visible := babsolutrelnullpunkt.down;
  cabsolutrelnullpunkt.visible := babsolutrelnullpunkt.down;
  labsolutrelnullpunktpunkt.visible := babsolutrelnullpunkt.down;
  cabsolutrelnullpunktpunkt.visible := babsolutrelnullpunkt.down;
end;

procedure TfrPunktverbindung.bAbsolutAbsNullpunktSetzenClick(Sender: TObject);
begin
  babsolutrelnullpunkt.down := False;
  babsolutrelnullpunktclick(self);
end;

procedure TfrPunktverbindung.bAbsolutNullpunktLoeschenClick(Sender: TObject);
begin
  babsolutabsnullpunktsetzen.down := False;
  babsolutrelnullpunkt.down := False;
  babsolutrelnullpunktclick(self);
end;

procedure TfrPunktverbindung.cAbsolutXChange(Sender: TObject);
begin
	labsolutfaktorx.visible := (cabsolutx.Text <> cfest) and (cabsolutx.Text <> '') and not ((cabsolutx.Text = cversatz) and rpolar.checked);
	if cabsolutx.Text = cversatz then
	begin
		labsolutfaktorx.Caption := '&Pixel:';
	end
	else
	begin
		if labsolutfaktorX.Caption = '&Pixel:' then eAbsolutFaktorX.Text := '1.000';
		labsolutfaktorx.Caption := 'Fac&tor:';
	end;
	eabsolutfaktorx.visible := labsolutfaktorx.visible;
	labsolutalternativeskalierungx.visible := (cabsolutx.Text <> cfest) and (cabsolutx.Text <> cversatz) and (cabsolutx.Text <> '');
	cabsolutalternativeskalierungx.visible := (cabsolutx.Text <> cfest) and (cabsolutx.Text <> cversatz) and (cabsolutx.Text <> '');
//	cabsolutxwie.visible := (cabsolutx.Text <> cfest) and (cabsolutx.Text <> cversatz) and (cabsolutx.Text <> '');
	px.visible := (cabsolutx.Text <> cfest) and (cabsolutx.Text <> cversatz) and (cabsolutx.Text <> '');
	if cabsoluty.Text = cversatz then
	begin
		labsolutfaktory.Caption := 'Pix&el:';
	end
	else
	begin
		if labsolutfaktorY.Caption = 'Pix&el:' then eAbsolutFaktorY.Text := '1.000';
		labsolutfaktory.Caption := 'Fact&or:';
	end;
	labsolutfaktory.visible := (cabsoluty.Text <> cfest) and (cabsoluty.Text <> '') and not ((cabsoluty.Text = cversatz) and rpolar.checked);
	eabsolutfaktory.visible := labsolutfaktory.visible;
	lAbsolutPhiNull.Visible := lAbsolutFaktorY.Visible and rPolar.Checked;
	eAbsolutPhiNull.Visible := lAbsolutPhiNull.Visible;
	if not rPolar.checked then
	begin
		labsolutalternativeskalierungy.visible := (cabsoluty.Text <> cfest) and (cabsoluty.Text <> cversatz) and (cabsoluty.Text <> '');
		cabsolutalternativeskalierungy.visible := (cabsoluty.Text <> cfest) and (cabsoluty.Text <> cversatz) and (cabsoluty.Text <> '');
//		cabsolutywie.visible := (cabsoluty.Text <> cfest) and (cabsoluty.Text <> cversatz) and (cabsoluty.Text <> '');
		py.visible := (cabsoluty.Text <> cfest) and (cabsoluty.Text <> cversatz) and (cabsoluty.Text <> '');
	end;
end;

procedure TfrPunktverbindung.cRelativDxChange(Sender: TObject);
begin
	lrelativfaktordx.visible := (crelativdx.Text <> '[ 0 ]') and (crelativdx.Text <> '');
  erelativfaktordx.visible := (crelativdx.Text <> '[ 0 ]') and (crelativdx.Text <> '');
  lrelativfaktordy.visible := (crelativdy.Text <> '[ 0 ]') and (crelativdy.Text <> '');
  erelativfaktordy.visible := (crelativdy.Text <> '[ 0 ]') and (crelativdy.Text <> '');
end;

procedure TfrPunktverbindung.bAbsolutWaehlenClick(Sender: TObject);
begin
  babsolutabsnullpunktsetzen.down := False;
  babsolutrelnullpunkt.down := True;
  labsolutrelnullpunkt.visible := True;
  cabsolutrelnullpunkt.visible := True;
  labsolutrelnullpunktpunkt.visible := True;
  cabsolutrelnullpunktpunkt.visible := True;
  bAbsolutNullpunktLoeschen.visible := True;
end;

procedure TfrPunktverbindung.bRelativZuClick(Sender: TObject);
begin
  brelativzu.down := True;
	xfixiert.Visible := False;
  xrelativ.Visible := False;
  xnachlaeufer.Visible := False;
  xkonstanteform.Visible := False;
  xabsolut.Visible := True;
  bAbsolutNullpunktLoeschen.Visible := False;
  bAbsolutNullpunktLoeschen.Visible := False;
  bevelAbsolut1.Visible := False;
	bAbsolutAbsNullpunktSetzen.Visible := False;
	bAbsolutRelNullpunkt.Visible := False;
  bevelAbsolut2.Visible := False;
  lAbsolutRelNullpunkt.Visible := False;
  cAbsolutRelNullpunkt.Visible := False;
  bAbsolutWaehlen.Visible := False;
  lAbsolutRelNullpunktPunkt.Visible := False;
  cAbsolutRelNullpunktPunkt.Visible := False;
end;

procedure TfrPunktverbindung.cAbsolutAlternativeSkalierungXClick(
  Sender: TObject);
begin
	cabsolutxwie.Visible := cabsolutalternativeskalierungx.checked and cabsolutalternativeskalierungx.visible;
	if cabsolutalternativeskalierungx.checked then cabsolutxwie.itemindex := maximum(0, cabsolutxwie.Items.IndexOf(trim(getonlyvarname(cabsolutx.text))));
end;

procedure TfrPunktverbindung.cAbsolutAlternativeSkalierungYClick(
	Sender: TObject);
begin
	cabsolutywie.Visible := cabsolutalternativeskalierungy.checked and cabsolutalternativeskalierungy.visible;
	if cabsolutalternativeskalierungy.checked then cabsolutywie.itemindex := maximum(0, cabsolutywie.Items.IndexOf(trim(getonlyvarname(cabsoluty.text))));
end;

procedure TfrPunktverbindung.lAbsolutAlternativeSkalierungXClick(
	Sender: TObject);
begin
	cAbsolutAlternativeSkalierungX.Checked := not cAbsolutAlternativeSkalierungX.Checked;
end;

procedure TfrPunktverbindung.lAbsolutAlternativeSkalierungYClick(
  Sender: TObject);
begin
	cAbsolutAlternativeSkalierungy.Checked := not cAbsolutAlternativeSkalierungy.Checked;
end;

procedure TfrPunktverbindung.rKartesischClick(Sender: TObject);
begin
	if rKartesisch.Checked then
	begin
		lx.Caption := '&x';
		ly.Caption := '&y';
		cAbsolutY.Left := 274;
		cAbsolutY.Width := 76;
		cAbsolutXChange(Self);
		lAbsolutPhiNull.Visible := False;
		eAbsolutPhiNull.Visible := False;
	end
	else
	begin
		lx.Caption := '&r';
		ly.Caption := '&phi';
//		lAbsolutFaktorY.visible := False;
//		eAbsolutFaktorY.visible := False;
//		eAbsolutFaktorY.Text := '1.000';
		cAbsolutY.Left := 283;
		cAbsolutY.Width := 67;
		cAbsolutAlternativeSkalierungY.visible := False;
		cAbsolutAlternativeSkalierungY.Checked := False;
		lAbsolutAlternativeSkalierungY.visible := False;
		pY.visible := False;
		rAbsolutYBereich.Checked := True;
	end;
end;

end.
