unit fwasladen;

interface

uses
  Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
  Buttons, StdCtrls, msutils, ExtCtrls;

type
  Twas_zuerst_ladenform = class(TForm)
    lprojekt: TLabel;
    bpakma_zuerst_laden: TSpeedButton;
    bvisedit_zuerst_laden: TSpeedButton;
    Bevel: TBevel;
    procedure bpakma_zuerst_ladenClick(Sender: TObject);
    procedure bvisedit_zuerst_ladenClick(Sender: TObject);
    procedure FormShow(Sender: TObject);
    procedure FormCreate(Sender: TObject);
    procedure FormHide(Sender: TObject);
  private
    { Private-Deklarationen }
  public
    altleft: Longint;
    { Public-Deklarationen }
  end;

var
  was_zuerst_ladenform: Twas_zuerst_ladenform;

implementation

uses pakmain;

{$R *.DFM}

procedure Twas_zuerst_ladenform.bpakma_zuerst_ladenClick(Sender: TObject);
begin
  modalresult := mrOk;
end;

procedure Twas_zuerst_ladenform.bvisedit_zuerst_ladenClick(Sender: TObject);
begin
	modalresult := mrCancel;
end;

procedure Twas_zuerst_ladenform.FormShow(Sender: TObject);
begin
  altleft := pakmaform.left;
  pakmaform.left := -2000;
	clientwidth := maximum(lprojekt.Width + 16, 181);
	left := (screen.Width - Width) div 2;
	top := (screen.Height - Height) div 2;
end;

procedure Twas_zuerst_ladenform.FormCreate(Sender: TObject);
begin
	bpakma_zuerst_laden.glyph.Width := 46;
	bpakma_zuerst_laden.glyph.Height := 16;
	bvisedit_zuerst_laden.glyph.Width := 46;
	bvisedit_zuerst_laden.glyph.Height := 16;
	bpakma_zuerst_laden.glyph.Canvas.copyrect(rect(0,0,46,16), was_zuerst_laden_bmp.canvas, classes.rect(0,0,46,16));
	bvisedit_zuerst_laden.glyph.Canvas.copyrect(rect(0,0,46,16), was_zuerst_laden_bmp.canvas, classes.rect(46,0,92,16));
end;

procedure Twas_zuerst_ladenform.FormHide(Sender: TObject);
begin
	pakmaform.left := altleft;
end;

end.