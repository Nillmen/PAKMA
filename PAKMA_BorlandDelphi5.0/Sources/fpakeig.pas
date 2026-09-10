unit fpakeig;

interface

uses
  Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
  StdCtrls, ColorGrd, ExtCtrls, Buttons;

type
  TPAKMAEinstellungenForm = class(TForm)
    GroupBox1: TGroupBox;
    rFreiPositionierbar: TRadioButton;
    rStetsRechtsOben: TRadioButton;
		babbruch: TButton;
    bok: TButton;
    cmehrerepakmainstanzen: TCheckBox;
    Label1: TLabel;
    GroupBox2: TGroupBox;
    lelementnamen: TLabel;
    belementnamen: TSpeedButton;
    Bevel1: TBevel;
    xfarbe: TGroupBox;
    banderefarbe: TSpeedButton;
    cgfarbe: TColorGrid;
    lmarken: TLabel;
    bmarken: TSpeedButton;
    GroupBox3: TGroupBox;
    cautofarbtiefe: TCheckBox;
    r8bit: TRadioButton;
    r16bit: TRadioButton;
    r24bit: TRadioButton;
    Label2: TLabel;
    xFehlerbehandlung: TGroupBox;
    rUngenaueExceptions: TRadioButton;
    rGenaueExceptions: TRadioButton;
    procedure FormShow(Sender: TObject);
    procedure bokClick(Sender: TObject);
    procedure cgfarbeChange(Sender: TObject);
    procedure banderefarbeClick(Sender: TObject);
    procedure babbruchClick(Sender: TObject);
    procedure rFreiPositionierbarClick(Sender: TObject);
    procedure rStetsRechtsObenClick(Sender: TObject);
    procedure belementnamenClick(Sender: TObject);
		procedure bmarkenClick(Sender: TObject);
		procedure cautofarbtiefeClick(Sender: TObject);
		procedure r8bitClick(Sender: TObject);
	private
		alt_left, alt_top: Longint;
		alt_html_aufruf, position_gesetzt: Boolean;
		alt_elementnamen_farbe, alt_marken_farbe: tcolor;
		nicht_update, farbtiefe_geaendert, AlteFehlerbehandlungGenau: Boolean;
		procedure zeichne_ausgabefenster;
    { Private-Deklarationen }
  public
    { Public-Deklarationen }
  end;

var
  PAKMAEinstellungenForm: TPAKMAEinstellungenForm;

implementation

uses pakmain, pakglob, ffarbe, msutils, fpakout, pakconst;

{$R *.DFM}

procedure TPAKMAEinstellungenForm.FormShow(Sender: TObject);
begin
  if not position_gesetzt then
  begin
    position_gesetzt := True;
	  Left := (PakmaForm.Width - Width) div 2 + PakmaForm.Left;
	  Top := (PakmaForm.Height - Height) div 2 + PakmaForm.Top;
  end;
  rFreiPositionierbar.Checked := not PakmaForm.HTML_Aufruf;
  rStetsRechtsOben.Checked := PakmaForm.HTML_Aufruf;
  nicht_update := False;
  alt_left := pakmaform.left;
  alt_top := pakmaform.top;
  alt_html_aufruf := pakmaform.html_aufruf;
  alt_elementnamen_farbe := pakmaform.elementnamen_farbe;
  alt_marken_farbe := pakmaform.marken_farbe;
  belementnamenclick(self);
  zeichne_farbe_glyph(belementnamen, pakmaform.elementnamen_farbe);
  zeichne_farbe_glyph(bmarken, pakmaform.marken_farbe);
  cautofarbtiefe.Checked := auto_farbtiefe;
  if bitsperpixel = 8 then r8bit.Checked := True
  else if bitsperpixel = 24 then r24bit.Checked := True
  else r16bit.Checked := True;
	farbtiefe_geaendert := False;
	if not compiler_vorhanden then xFehlerbehandlung.Enabled := False;
	AlteFehlerbehandlungGenau := rGenaueExceptions.Checked;
end;

procedure TPAKMAEinstellungenForm.bokClick(Sender: TObject);
begin
	if farbtiefe_geaendert then messagedlg('Die neuen Einstellungen für die Farbtiefe werden erst nach einem Neustart von PAKMA aktiv.', mtInformation, [mbOK], 0);
	//	PakmaForm.HTML_Aufruf := rStetsRechtsOben.Checked;
	if not netz then
	begin
		writeIniString('PAKMA.INI', 'Position_Oben_Rechts', booleantostring(PakmaForm.HTML_Aufruf));
		writeIniString('PAKMA.INI', 'Elementnamen_farbe', stri(pakmaform.elementnamen_farbe));
		writeIniString('PAKMA.INI', 'Marken_farbe', stri(pakmaform.marken_farbe));
		writeIniString('PAKMA.INI', 'Automatischer_Farbtiefenwechsel', booleantostring(cautofarbtiefe.Checked));
		if r8bit.Checked then writeIniString('PAKMA.INI', 'Farbtiefe', '8')
		else if r16bit.Checked then writeIniString('PAKMA.INI', 'Farbtiefe', '16')
		else if r24bit.Checked then writeIniString('PAKMA.INI', 'Farbtiefe', '24');
	end;
	//  PakmaForm.FormResize(Self);
	//  pakmaform.elementnamen_farbe:=cgfarbe.foregroundcolor;
	if AlteFehlerbehandlungGenau <> rGenaueExceptions.Checked then compiliert := id_nicht_compiliert;
end;

procedure TPAKMAEinstellungenForm.cgfarbeChange(Sender: TObject);
begin
  if not nicht_update then
  begin
    if belementnamen.down then
    begin
      pakmaform.elementnamen_farbe := cgfarbe.ForegroundColor;
      zeichne_farbe_glyph(belementnamen, pakmaform.elementnamen_farbe);
    end
    else if bmarken.down then
    begin
      pakmaform.marken_farbe := cgfarbe.ForegroundColor;
      zeichne_farbe_glyph(bmarken, pakmaform.marken_farbe);
    end;
    zeichne_ausgabefenster;
  end;
end;

procedure TPAKMAEinstellungenForm.banderefarbeClick(Sender: TObject);
begin
  if belementnamen.down then
  begin
    farbdialog.Caption := 'Choose color of element name';
    farbdialog.color := pakmaform.elementnamen_farbe;
    if farbdialog.showmodal = mrOk then
    begin
      nicht_update := True;
      cgfarbe.foregroundindex := cgfarbe.ColorToIndex(farbdialog.color);
      nicht_update := False;
      pakmaform.elementnamen_farbe := farbdialog.color;
      zeichne_ausgabefenster;
      zeichne_farbe_glyph(belementnamen, pakmaform.elementnamen_farbe);
    end;
  end
  else if bmarken.down then
  begin
    farbdialog.Caption := 'Markenfarbe auswählen';
    farbdialog.color := pakmaform.marken_farbe;
    if farbdialog.showmodal = mrOk then
    begin
      nicht_update := True;
      cgfarbe.foregroundindex := cgfarbe.ColorToIndex(farbdialog.color);
      nicht_update := False;
      pakmaform.marken_farbe := farbdialog.color;
      zeichne_ausgabefenster;
      zeichne_farbe_glyph(bmarken, pakmaform.marken_farbe);
    end;
  end;
end;

procedure TPAKMAEinstellungenForm.babbruchClick(Sender: TObject);
begin
  pakmaform.html_aufruf := alt_html_aufruf;
  if not alt_html_aufruf then
  begin
    pakmaform.left := alt_left;
    pakmaform.top := alt_top;
  end
  else pakmaform.formresize(self);
  pakmaform.elementnamen_farbe := alt_elementnamen_farbe;
  pakmaform.marken_farbe := alt_marken_farbe;
  zeichne_ausgabefenster;
end;

procedure TPAKMAEinstellungenForm.rFreiPositionierbarClick(Sender: TObject);
begin
  pakmaform.html_aufruf := False;
  pakmaform.left := alt_left;
  pakmaform.top := alt_top;
end;

procedure TPAKMAEinstellungenForm.rStetsRechtsObenClick(Sender: TObject);
begin
  pakmaform.html_aufruf := True;
  pakmaform.formresize(self);
  SetFocus;
end;

procedure TPAKMAEinstellungenForm.belementnamenClick(Sender: TObject);
begin
  belementnamen.down := True;
  xfarbe.Caption := ' Elementnamen ';
  nicht_update := True;
  cgfarbe.foregroundindex := cgfarbe.ColorToIndex(pakmaform.elementnamen_farbe);
  nicht_update := False;
end;

procedure tpakmaeinstellungenform.zeichne_ausgabefenster;
var 
  zaehler: Longint;
begin
  for zaehler := 0 to pakmaform.ausgaben^.Count - 1 do tgedit(pakmaform.ausgaben^.items[zaehler]).redraw(True);
end;

procedure TPAKMAEinstellungenForm.bmarkenClick(Sender: TObject);
begin
  bmarken.down := True;
  xfarbe.Caption := ' Marken ';
  nicht_update := True;
  cgfarbe.foregroundindex := cgfarbe.ColorToIndex(pakmaform.marken_farbe);
  nicht_update := False;
end;

procedure TPAKMAEinstellungenForm.cautofarbtiefeClick(Sender: TObject);
begin
  farbtiefe_geaendert := True;
  r8bit.Enabled := cautofarbtiefe.Checked;
  r16bit.Enabled := cautofarbtiefe.Checked;
  r24bit.Enabled := cautofarbtiefe.Checked;
end;

procedure TPAKMAEinstellungenForm.r8bitClick(Sender: TObject);
begin
	farbtiefe_geaendert := True;
end;

end.
