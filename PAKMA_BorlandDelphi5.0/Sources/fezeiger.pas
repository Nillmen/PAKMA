unit fezeiger;

interface

uses
  Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
  ExtCtrls, StdCtrls, Buttons, elemente;

type
  Tdlg_zeigerinstrument = class(TForm)
    Label1: TLabel;
    cid_gr_varliste: TComboBox;
    bok: TBitBtn;
    babbruch: TBitBtn;
    lname: TLabel;
    ename: TEdit;
    Bevel2: TBevel;
    procedure bhilfeClick(Sender: TObject);
    procedure FormShow(Sender: TObject);
    procedure enameChange(Sender: TObject);
  private
  	position_gesetzt: boolean;
    { Private-Deklarationen }
  public
    element: pelement;
    { Public-Deklarationen }
  end;

var
  dlg_zeigerinstrument: Tdlg_zeigerinstrument;

implementation

uses pakglob, pakmain, fpakout;

{$R *.DFM}

procedure Tdlg_zeigerinstrument.bhilfeClick(Sender: TObject);
begin
  CallHilfe(Handle, 201);
end;

procedure Tdlg_zeigerinstrument.FormShow(Sender: TObject);
begin
  if not position_gesetzt then
  begin
    position_gesetzt := True;
	  left := (pakmaform.Width - Width) div 2 + pakmaform.left;
	  top := (pakmaform.Height - Height) div 2 + pakmaform.top;
  end;
  enameChange(self);
end;

procedure Tdlg_zeigerinstrument.enameChange(Sender: TObject);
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
  bok.Enabled := not exists;
end;

end.