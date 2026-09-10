unit fautofun;

interface

uses
  Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
  StdCtrls, ExtCtrls, Buttons;

type
  Tautofunktionenform = class(TForm)
		bok: TBitBtn;
		babbruch: TBitBtn;
    Panel1: TPanel;
		cid_aindent: TCheckBox;
    cid_acheck: TCheckBox;
    cid_aassign: TCheckBox;
		cid_aformat: TCheckBox;
    cid_akompr: TCheckBox;
    procedure FormShow(Sender: TObject);
  private
    { Private-Deklarationen }
  public
    { Public-Deklarationen }
  end;

var
  autofunktionenform: Tautofunktionenform;

implementation

uses pakmain;

{$R *.DFM}

procedure Tautofunktionenform.FormShow(Sender: TObject);
begin
	left := (pakmaform.Width - Width) div 2 + pakmaform.left;
	top := (pakmaform.Height - Height) div 2 + pakmaform.top;
end;

end.
