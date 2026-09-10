unit fdebug;

interface

uses
  Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
  StdCtrls, CPort, CPortCtl, ExtCtrls;

type
  Tdebugform = class(TForm)
    Label1: TLabel;
    Label2: TLabel;
    Label3: TLabel;
    Memo1: TMemo;
    Label4: TLabel;
    procedure Button1Click(Sender: TObject);
    procedure FormShow(Sender: TObject);
  private
    { Private-Deklarationen }
  public
    { Public-Deklarationen }
  end;

var
  debugform: Tdebugform;

implementation

uses pakmain;

{$R *.DFM}

procedure Tdebugform.Button1Click(Sender: TObject);
begin
end;

{$h+}
procedure Tdebugform.FormShow(Sender: TObject);
begin
	left := 0;
  top := 0;
end;

end.