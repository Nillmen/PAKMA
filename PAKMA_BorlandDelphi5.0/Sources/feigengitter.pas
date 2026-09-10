unit feigengitter;

interface

uses
  Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
  Grids, Outline, DirOutln, ComCtrls, ToolWin, ExtCtrls, Buttons, StdCtrls,
  ColorGrd, Spin, pakmain;

type
  Tgitterform = class(TForm)
    xfarbe: TGroupBox;
    banderefarbe: TSpeedButton;
    cgfarbe: TColorGrid;
    GroupBox1: TGroupBox;
    rhinterallenelementen: TRadioButton;
    rvorallenelementen: TRadioButton;
    GroupBox2: TGroupBox;
    egitterursprungx: TSpinEdit;
    egitterursprungy: TSpinEdit;
    Label1: TLabel;
    Label2: TLabel;
    Label3: TLabel;
    egitterweite: TSpinEdit;
    babbruch: TButton;
    bok: TButton;
    procedure banderefarbeClick(Sender: TObject);
    procedure cgfarbeChange(Sender: TObject);
    procedure FormShow(Sender: TObject);
    procedure egitterursprungxChange(Sender: TObject);
    procedure babbruchClick(Sender: TObject);
  private
    nicht_update, position_gesetzt: boolean;
    alt_gitterfarbe: tcolor;
    alt_gitterposition: tgitterposition;
    alt_gitterursprungx, alt_gitterursprungy, alt_gitterweite: Integer;
    procedure zeichne_ausgabefenster;
    { Private-Deklarationen }
  public
    { Public-Deklarationen }
  end;

var
  gitterform: Tgitterform;

implementation

{$R *.DFM}

uses fpakout, ffarbe, msutils;

procedure Tgitterform.zeichne_ausgabefenster;
var 
  zaehler: Integer;
begin
  if pakmaform.gitteranzeigen then for zaehler := 0 to pakmaform.ausgaben.Count - 1 do tgedit(pakmaform.ausgaben.items[zaehler]).neu_zeichnen;
end;

procedure Tgitterform.banderefarbeClick(Sender: TObject);
begin
  farbdialog.Caption := 'Choose grid color';
  farbdialog.color := pakmaform.gitterfarbe;
  if farbdialog.showmodal = mrOk then
  begin
    nicht_update := True;
    cgfarbe.foregroundindex := cgfarbe.ColorToIndex(farbdialog.color);
    nicht_update := False;
    pakmaform.gitterfarbe := farbdialog.color;
    banderefarbe.Font.color := cgfarbe.ForegroundColor;
    zeichne_ausgabefenster;
  end;
end;

procedure Tgitterform.cgfarbeChange(Sender: TObject);
begin
  if not nicht_update then
  begin
    pakmaform.gitterfarbe := cgfarbe.ForegroundColor;
    banderefarbe.Font.color := cgfarbe.ForegroundColor;
    zeichne_ausgabefenster;
  end;
end;

procedure Tgitterform.FormShow(Sender: TObject);
begin
  if not position_gesetzt then
  begin
    position_gesetzt := True;
		left := (pakmaform.Width - Width) div 2 + pakmaform.left;
	  top := (pakmaform.Height - Height) div 2 + pakmaform.top;
  end;
  alt_gitterursprungx := pakmaform.gitterursprungx;
  alt_gitterursprungy := pakmaform.gitterursprungy;
  alt_gitterweite := pakmaform.gitterweite;
  alt_gitterposition := pakmaform.gitterposition;
  alt_gitterfarbe := pakmaform.gitterfarbe;

  nicht_update := True;
  egitterursprungx.Value := pakmaform.gitterursprungx;
  egitterursprungy.Value := pakmaform.gitterursprungy;
  egitterweite.Value := pakmaform.gitterweite;
  if pakmaform.gitterposition = gphinterallenelementen then rhinterallenelementen.Checked := True 
  else rvorallenelementen.Checked := True;
  cgfarbe.foregroundindex := cgfarbe.ColorToIndex(pakmaform.gitterfarbe);
  banderefarbe.Font.color := pakmaform.gitterfarbe;
  nicht_update := False;
end;

procedure Tgitterform.egitterursprungxChange(Sender: TObject);
begin
  if not nicht_update then
  begin
    pakmaform.gitterursprungx := egitterursprungx.Value;
    pakmaform.gitterursprungy := egitterursprungy.Value;
    pakmaform.gitterweite := maximum(egitterweite.Value, egitterweite.MinValue);
    if rhinterallenelementen.Checked then pakmaform.gitterposition := gphinterallenelementen 
    else pakmaform.gitterposition := gpvorallenelementen;
    zeichne_ausgabefenster;
  end;
end;

procedure Tgitterform.babbruchClick(Sender: TObject);
begin
  pakmaform.gitterursprungx := alt_gitterursprungx;
  pakmaform.gitterursprungy := alt_gitterursprungy;
  pakmaform.gitterweite := alt_gitterweite;
  pakmaform.gitterposition := alt_gitterposition;
  pakmaform.gitterfarbe := alt_gitterfarbe;
  zeichne_ausgabefenster;
end;

end.