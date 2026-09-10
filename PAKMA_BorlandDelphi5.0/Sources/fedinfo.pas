unit fedinfo;

interface

uses
  Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
  StdCtrls, Buttons;

type
  Teditor_info = class(TForm)
    Label1: TLabel;
    Label2: TLabel;
    bokay: TBitBtn;
    procedure FormShow(Sender: TObject);
  private
    { Private-Deklarationen }
  public
    { Public-Deklarationen }
  end;

var
  editor_info: Teditor_info;

implementation

uses pakmain;

{$R *.DFM}

procedure Teditor_info.FormShow(Sender: TObject);
begin
  left := (pakmaform.Width - Width) div 2 + pakmaform.left;
  top := (pakmaform.Height - Height) div 2 + pakmaform.top;
end;

end.