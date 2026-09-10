unit frange;

interface

uses
  Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
  StdCtrls, Buttons;

type
  Trange = class(TForm)
    Label1: TLabel;
    elaufvariable: TEdit;
    Label2: TLabel;
    ereferenz: TEdit;
    Label3: TLabel;
    elinks: TEdit;
    Label4: TLabel;
    erechts: TEdit;
    Label5: TLabel;
    ebezeichnung: TEdit;
    bok: TBitBtn;
    babbruch: TBitBtn;
    procedure FormShow(Sender: TObject);
  private
    { Private-Deklarationen }
  public
    { Public-Deklarationen }
  end;

var
  range: Trange;

implementation

uses pakmain;

{$R *.DFM}

procedure Trange.FormShow(Sender: TObject);
begin
  left := (pakmaform.Width - Width) div 2 + pakmaform.left;
  top := (pakmaform.Height - Height) div 2 + pakmaform.top;
end;

end.