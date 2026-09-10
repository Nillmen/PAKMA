unit finfodlg;

interface

uses
  Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
  StdCtrls, Buttons;

type
  Tinfo_dialog = class(TForm)
    mid_infofeld: TMemo;
    bok: TBitBtn;
    procedure FormShow(Sender: TObject);
  private
    { Private-Deklarationen }
  public
    { Public-Deklarationen }
  end;

var
  info_dialog: Tinfo_dialog;

implementation

{$R *.DFM}

procedure Tinfo_dialog.FormShow(Sender: TObject);
begin
  left := (screen.Width - Width) div 2;
  top := (screen.Height - Height) div 2;
end;

end.