unit febenengruppen;

interface

uses
  Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
  Buttons, StdCtrls, CheckLst;

type
  Tebenengruppenform = class(TForm)
    bneu: TSpeedButton;
    bloeschen: TSpeedButton;
    cebenen: TCheckListBox;
    cebenengruppe: TComboBox;
    Label1: TLabel;
    procedure FormShow(Sender: TObject);
  private
    { Private-Deklarationen }
  public
    { Public-Deklarationen }
  end;

var
  ebenengruppenform: Tebenengruppenform;

implementation

uses pakmain, febenen, msutils;

{$R *.DFM}

procedure Tebenengruppenform.FormShow(Sender: TObject);
begin
  if ebenenform.showing then
  begin
    if pakmaform.left + pakmaform.Width - Width - 4 >= ebenenform.left + ebenengruppenform.Width then left := pakmaform.left + pakmaform.Width - Width - 4
    else left := maximum(0,ebenenform.left - Width);
  end
  else left := pakmaform.left + pakmaform.Width - Width - 4;
  top := pakmaform.top + pakmaform.Height - pakmaform.StatusBar.Height - 4 - Height;
end;

end.