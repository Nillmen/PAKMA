unit feschieb;

interface

uses
  Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
  ExtCtrls, StdCtrls, Buttons;

type
  Tdlg_schieber = class(TForm)
    babbruch: TBitBtn;
    bok: TBitBtn;
    GroupBox1: TGroupBox;
    rid_linear: TRadioButton;
    rid_logarith: TRadioButton;
    GroupBox2: TGroupBox;
    Label4: TLabel;
    eid_minwert: TEdit;
    Label5: TLabel;
    eid_maxwert: TEdit;
    Label6: TLabel;
    eid_gd_scale_x: TEdit;
    GroupBox3: TGroupBox;
    Label1: TLabel;
    eid_var: TEdit;

    Label2: TLabel;
    eid_gr_komm: TEdit;
    Label3: TLabel;
    eid_gr_einheit: TEdit;
    GroupBox4: TGroupBox;
    rid_hor: TRadioButton;
    rid_vert: TRadioButton;
    eid_gr_komm2: TEdit;
    lname: TLabel;
    ename: TEdit;
    Bevel2: TBevel;
    GroupBox5: TGroupBox;
    rstart: TRadioButton;
    rimmer: TRadioButton;
    procedure FormShow(Sender: TObject);
    procedure bhilfeClick(Sender: TObject);
    procedure enameChange(Sender: TObject);
  private
  	position_gesetzt: boolean;
    { Private-Deklarationen }
  public
    element: pointer;
    { Public-Deklarationen }
  end;

var
  dlg_schieber: Tdlg_schieber;

implementation

uses pakglob, pakmain, fpakout, elemente;

{$R *.DFM}

procedure Tdlg_schieber.FormShow(Sender: TObject);
begin
  if not position_gesetzt then
  begin
    position_gesetzt := True;
	  left := (pakmaform.Width - Width) div 2 + pakmaform.left;
	  top := (pakmaform.Height - Height) div 2 + pakmaform.top;
  end;
  enameChange(self);
end;

procedure Tdlg_schieber.bhilfeClick(Sender: TObject);
begin
  CallHilfe(Handle, 201);
end;

procedure Tdlg_schieber.enameChange(Sender: TObject);
var 
  zaehler1, zaehler2: Longint;
  exists: Boolean;
begin
  exists := ename.Text = '';
  for zaehler1 := 0 to pakmaform.ausgaben.Count - 1 do for zaehler2 := 0 to tgedit(pakmaform.ausgaben.items[zaehler1]).liste.Count - 1 do
      if (pelement(tgedit(pakmaform.ausgaben.items[zaehler1]).liste.items[zaehler2]).Name = ename.Text) and (pelement(tgedit(pakmaform.ausgaben.items[zaehler1]).liste.items[zaehler2]) <> pelement(element)) then
        exists := True;
  if exists then lname.font.color := clred 
  else lname.font.color := clwindowtext;
  bok.Enabled := not exists;
end;

end.