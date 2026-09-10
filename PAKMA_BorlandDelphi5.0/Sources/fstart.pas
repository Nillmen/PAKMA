unit fstart;

interface

uses
  Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
  StdCtrls, Buttons, ExtCtrls;

type
  Tstartdialog = class(TForm)
    Label1: TLabel;
    Label2: TLabel;
    Label3: TLabel;
    Label4: TLabel;
    Label5: TLabel;
    Panel1: TPanel;
    Panel0: TPanel;
    Label6: TLabel;
    cid_used_1: TCheckBox;
    Label7: TLabel;
    rid_save_1: TRadioButton;
    Label8: TLabel;
    Label9: TLabel;
    Panel2: TPanel;
    Label10: TLabel;
    cid_used_2: TCheckBox;
    rid_save_2: TRadioButton;
    Panel3: TPanel;
    Label11: TLabel;
    cid_used_3: TCheckBox;
    rid_save_3: TRadioButton;
    Panel4: TPanel;
    Label12: TLabel;
    cid_used_4: TCheckBox;
    rid_save_4: TRadioButton;
    Bevel1: TBevel;
    Bevel2: TBevel;
    Bevel3: TBevel;
    Bevel4: TBevel;
    Bevel5: TBevel;
    Label13: TLabel;
    Label14: TLabel;
    cid_graphzeichnen_1: TCheckBox;
    cid_graphzeichnen_2: TCheckBox;
    cid_graphzeichnen_3: TCheckBox;
    cid_graphzeichnen_4: TCheckBox;
    rid_clear: TRadioButton;
    cid_roll: TCheckBox;
    bok: TBitBtn;
    babbruch: TBitBtn;
    procedure FormShow(Sender: TObject);
    procedure bokClick(Sender: TObject);
    procedure rid_save_1Click(Sender: TObject);
    procedure rid_clearClick(Sender: TObject);
    procedure rid_save_2Click(Sender: TObject);
    procedure rid_save_3Click(Sender: TObject);
    procedure rid_save_4Click(Sender: TObject);
  private
    { Private-Deklarationen }
  public
    procedure check_graphzeichnen;
    { Public-Deklarationen }
  end;

var
  startdialog: Tstartdialog;

implementation

uses pakglob, pakmain, paksave, fpakout, elemente, pakgraf, msutils;

{$R *.DFM}

procedure tstartdialog.check_graphzeichnen;
begin
  cid_graphzeichnen_1.Enabled := cid_used_1.Checked or rid_save_1.Checked;
  cid_graphzeichnen_2.Enabled := cid_used_2.Checked or rid_save_2.Checked;
  cid_graphzeichnen_3.Enabled := cid_used_3.Checked or rid_save_3.Checked;
  cid_graphzeichnen_4.Enabled := cid_used_4.Checked or rid_save_4.Checked;
  cid_graphzeichnen_1.Checked := altdraw1 and cid_graphzeichnen_1.Enabled;
  cid_graphzeichnen_2.Checked := altdraw2 and cid_graphzeichnen_2.Enabled;
  cid_graphzeichnen_3.Checked := altdraw3 and cid_graphzeichnen_3.Enabled;
  cid_graphzeichnen_4.Checked := altdraw4 and cid_graphzeichnen_4.Enabled;
end;

procedure Tstartdialog.FormShow(Sender: TObject);

begin
  left := (pakmaform.Width - Width) div 2 + pakmaform.left;
  top := (pakmaform.Height - Height) div 2 + pakmaform.top;
  cid_roll.Checked := roll;
  cid_used_1.Checked := (fileexists(values_1) and fileexists(list_1) and fileexists(dat_1));
  cid_used_2.Checked := (fileexists(values_2) and fileexists(list_2) and fileexists(dat_2));
  cid_used_3.Checked := (fileexists(values_3) and fileexists(list_3) and fileexists(dat_3));
  cid_used_4.Checked := (fileexists(values_4) and fileexists(list_4) and fileexists(dat_4));
  rid_clear.Checked := data_store = 0;
  rid_save_1.Checked := data_store = 1;
  rid_save_2.Checked := data_store = 2;
  rid_save_3.Checked := data_store = 3;
  rid_save_4.Checked := data_store = 4;
  check_graphzeichnen;
end;

procedure Tstartdialog.bokClick(Sender: TObject);
var 
  pz: Integer;
  procedure check_fenster(p: tgedit);
  var 
    pz: Integer;
    procedure graphzeichnen(teil: pelement);
    begin
      if teil^.typ = ed_graph then with pgrafenfenster(teil)^ do
        begin
          draw[1] := cid_graphzeichnen_1.Checked;
          altdraw1 := draw[1];
          draw[2] := cid_graphzeichnen_2.Checked;
          altdraw2 := draw[2];
          draw[3] := cid_graphzeichnen_3.Checked;
          altdraw3 := draw[3];
          draw[4] := cid_graphzeichnen_4.Checked;
          altdraw4 := draw[4];
        end;
    end;
  begin
    for pz := 0 to p.liste^.Count - 1 do graphzeichnen(pelement(p.liste^.items[pz]));
  end;
begin
  roll := cid_roll.Checked;
  if rid_clear.Checked then data_store := 0;
  if rid_save_1.Checked then data_store := 1;
  if rid_save_2.Checked then data_store := 2;
  if rid_save_3.Checked then data_store := 3;
  if rid_save_4.Checked then data_store := 4;
  for pz := 0 to pakmaform.ausgaben^.Count - 1 do check_fenster(tgedit(pakmaform.ausgaben^.items[pz]));
end;

procedure Tstartdialog.rid_save_1Click(Sender: TObject);
begin
  rid_clear.Checked := False;
  rid_save_2.Checked := False;
  rid_save_3.Checked := False;
  rid_save_4.Checked := False;
  check_graphzeichnen;
end;

procedure Tstartdialog.rid_clearClick(Sender: TObject);
begin
  rid_save_1.Checked := False;
  rid_save_2.Checked := False;
  rid_save_3.Checked := False;
  rid_save_4.Checked := False;
  check_graphzeichnen;
end;

procedure Tstartdialog.rid_save_2Click(Sender: TObject);
begin
  rid_clear.Checked := False;
  rid_save_1.Checked := False;
  rid_save_3.Checked := False;
  rid_save_4.Checked := False;
  check_graphzeichnen;
end;

procedure Tstartdialog.rid_save_3Click(Sender: TObject);
begin
  rid_clear.Checked := False;
  rid_save_1.Checked := False;
  rid_save_2.Checked := False;
  rid_save_4.Checked := False;
  check_graphzeichnen;
end;

procedure Tstartdialog.rid_save_4Click(Sender: TObject);
begin
  rid_clear.Checked := False;
  rid_save_1.Checked := False;
  rid_save_2.Checked := False;
  rid_save_3.Checked := False;
  check_graphzeichnen;
end;

end.