unit fegross;

interface

uses
  Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
  StdCtrls, Buttons, ExtCtrls, elemente;

type
  Tdlg_grossanzeige = class(TForm)
    Label1: TLabel;
    cid_ge_varliste: TComboBox;
    Panel1: TPanel;
    Label2: TLabel;
    Label3: TLabel;
    eid_gr_feldgr: TEdit;
    eid_gr_nachk: TEdit;
    eid_gr_einheit: TEdit;
    Label4: TLabel;
    Label5: TLabel;
    eid_gr_komm: TEdit;
    Label6: TLabel;
    Panel2: TPanel;
    rid_gr_zuweis: TRadioButton;
    rid_gr_nurzahl: TRadioButton;
    Label7: TLabel;
    Label8: TLabel;
    bok: TBitBtn;
    babbruch: TBitBtn;
    lname: TLabel;
    ename: TEdit;
    Bevel2: TBevel;
    Label9: TLabel;
    cid_farbe: TComboBox;
    procedure FormShow(Sender: TObject);
    procedure bhilfeClick(Sender: TObject);
    procedure enameChange(Sender: TObject);
  private
  		position_gesetzt: boolean;
    { Private-Deklarationen }
  public
    element: pelement;
    { Public-Deklarationen }
  end;

var
  dlg_grossanzeige: Tdlg_grossanzeige;

implementation

uses pakglob, pakmain, fpakout;

{$R *.DFM}

procedure Tdlg_grossanzeige.FormShow(Sender: TObject);
begin
  if not position_gesetzt then
  begin
    position_gesetzt := True;
	  left := (pakmaform.Width - Width) div 2 + pakmaform.left;
  	top := (pakmaform.Height - Height) div 2 + pakmaform.top;
  end;
  enameChange(self);
end;

procedure Tdlg_grossanzeige.bhilfeClick(Sender: TObject);
begin
  CallHilfe(Handle, 201);
end;

procedure Tdlg_grossanzeige.enameChange(Sender: TObject);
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