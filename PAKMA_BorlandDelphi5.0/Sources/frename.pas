unit frename;

interface

uses
  Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
  StdCtrls, Buttons;

type
  Trenameset = class(TForm)
    Label1: TLabel;
    Label3: TLabel;
    eid_oldname: TEdit;
    Label4: TLabel;
    eid_newname: TEdit;
    bok: TBitBtn;
    babbruch: TBitBtn;
    procedure FormShow(Sender: TObject);
  private
    { Private-Deklarationen }
  public
    { Public-Deklarationen }
  end;

var
  renameset: Trenameset;

implementation

uses pakmain;

{$R *.DFM}

procedure Trenameset.FormShow(Sender: TObject);
begin
  left := (pakmaform.Width - Width) div 2 + pakmaform.left;
  top := (pakmaform.Height - Height) div 2 + pakmaform.top;
  eid_newname.SetFocus;
end;

end.

