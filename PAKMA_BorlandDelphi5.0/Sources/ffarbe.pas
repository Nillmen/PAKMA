unit ffarbe;

interface

uses
  Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
  ExtCtrls, StdCtrls, ColorGrd, buttons, Spin, msutils;

type
  TFarbdialog = class(TForm)
    Farbfeld: TPaintBox;
    Bevel1: TBevel;
    bok: TButton;
    babbrechen: TButton;
    farbauswahl: TPaintBox;
    Bevel2: TBevel;
    Label1: TLabel;
    Label2: TLabel;
    Label3: TLabel;
    Label4: TLabel;
    Bevel3: TBevel;
    swfeld: TPaintBox;
    Bevel5: TBevel;
    zrot: TSpinEdit;
    zgruen: TSpinEdit;
    zblau: TSpinEdit;
    farbbild: TImage;
    swbild: TImage;
    bhtuerkis: TSpeedButton;
    bhblau: TSpeedButton;
    bhrosa: TSpeedButton;
    bhrot: TSpeedButton;
    bhgelb: TSpeedButton;
    bhgruen: TSpeedButton;
    bdtuerkis: TSpeedButton;
    bdblau: TSpeedButton;
    bdrosa: TSpeedButton;
    bdrot: TSpeedButton;
    bdgelb: TSpeedButton;
    bdgruen: TSpeedButton;
    procedure FarbfeldPaint(Sender: TObject);
    procedure FarbfeldMouseDown(Sender: TObject; Button: TMouseButton;
      Shift: TShiftState; X, Y: Integer);
    procedure FarbfeldMouseUp(Sender: TObject; Button: TMouseButton;
      Shift: TShiftState; X, Y: Integer);
    procedure FarbfeldMouseMove(Sender: TObject; Shift: TShiftState; X,
      Y: Integer);
    procedure FormShow(Sender: TObject);
    procedure FormCreate(Sender: TObject);
    procedure FormDestroy(Sender: TObject);
    procedure zrotExit(Sender: TObject);
    procedure zrotChange(Sender: TObject);
    procedure zgruenChange(Sender: TObject);
    procedure zblauChange(Sender: TObject);
    procedure bokClick(Sender: TObject);
    procedure farbauswahlPaint(Sender: TObject);
    procedure swfeldMouseDown(Sender: TObject; Button: TMouseButton;
      Shift: TShiftState; X, Y: Integer);
    procedure swfeldMouseMove(Sender: TObject; Shift: TShiftState; X,
      Y: Integer);
    procedure swfeldMouseUp(Sender: TObject; Button: TMouseButton;
      Shift: TShiftState; X, Y: Integer);
    procedure swfeldPaint(Sender: TObject);
    procedure bfarbeclick(Sender: TObject);
  private
    creating: Boolean;
    oldx, oldy: Integer;
    leftdown: Boolean;
    bitmap, swbitmap: tbitmap;
    r, g, b: Byte;
    { Private-Deklarationen }
  public
    color: Longint;
    procedure getcolor(feld: tpaintbox; bmp: tbitmap; x, y: Integer);
    procedure setcolor(ncolor: tcolor);
    procedure checkcolor;
    procedure changecolor;
    { Public-Deklarationen }
  end;

var
  Farbdialog: TFarbdialog;

implementation

uses pakmain;

{$R *.DFM}

procedure TFarbdialog.FarbfeldPaint(Sender: TObject);
var 
  pz, pz2: Longint;
begin
  farbfeld.canvas.draw(0,0,bitmap);
  getcolor(farbfeld, bitmap, oldx, oldy);
end;

procedure TFarbdialog.FarbfeldMouseDown(Sender: TObject;
  Button: TMouseButton; Shift: TShiftState; X, Y: Integer);
begin
  leftdown := button = mbleft;
  if button = mbleft then
  begin
    oldx := x;
    oldy := y;
    getcolor(farbfeld, bitmap, x, y);
  end;
end;

procedure tfarbdialog.getcolor(feld: tpaintbox; bmp: tbitmap; x, y: Integer);
var 
  tempcolor: tcolor;
begin
  if (x <> -1) and (y <> -1) then
  begin
    x := maximum(x, 0);
    x := minimum(x, feld.Width - 1);
    y := maximum(y, 0);
    y := minimum(y, feld.Height - 1);
    feld.canvas.draw(0,0,bmp);
    with farbauswahl.canvas do
    begin
      brush.color := feld.canvas.pixels[x, y];
      pen.color := feld.canvas.pixels[x, y];
      rectangle(0,0,farbauswahl.Width, farbauswahl.Height);
    end;
    tempcolor := feld.canvas.pixels[x, y];
    r := getrvalue(tempcolor);
    g := getgvalue(tempcolor);
    b := getbvalue(tempcolor);
    zrot.Value := r;
    zgruen.Value := g;
    zblau.Value := b;
    with feld.canvas do
    begin
      pen.Width := 3;
      pen.color := clblack;
      moveto(x - 8,y);
      lineto(x - 4,y);
      moveto(x + 1,y - 9);
      lineto(x + 1,y - 5);
      moveto(x + 6,y);
      lineto(x + 10,y);
      moveto(x + 1,y + 5);
      lineto(x + 1,y + 9);
    end;
    oldx := x;
    oldy := y;
    color := feld.canvas.pixels[x, y];
    checkcolor;
  end;
end;

procedure TFarbdialog.FarbfeldMouseUp(Sender: TObject;
  Button: TMouseButton; Shift: TShiftState; X, Y: Integer);
begin
  if button = mbleft then
  begin
    oldx := x;
    oldy := y;
    getcolor(farbfeld, bitmap, x, y);
    leftdown := False;
  end;
end;

procedure TFarbdialog.FarbfeldMouseMove(Sender: TObject;
  Shift: TShiftState; X, Y: Integer);
begin
  if leftdown then
  begin
    oldx := x;
    oldy := y;
    getcolor(farbfeld, bitmap, x, y);
  end;
end;

procedure TFarbdialog.FormShow(Sender: TObject);

  procedure drawcolor(nfarbe: tcolor; i_box: timage);
  begin
    i_box.canvas.brush.color := nfarbe;
    i_box.canvas.pen.color := nfarbe;
    i_box.canvas.rectangle(0,0,42,17);
  end;
begin
  left := (pakmaform.Width - Width) div 2 + pakmaform.left;
  top := (pakmaform.Height - Height) div 2 + pakmaform.top;
  leftdown := False;
  farbfeld.canvas.draw(0,0,bitmap);
  swfeld.canvas.draw(0,0,swbitmap);
  farbauswahlpaint(self);
  oldx := -1;
  oldy := -1;
  creating := True;
  zrot.Value := getrvalue(color);
  zgruen.Value := getgvalue(color);
  zblau.Value := getbvalue(color);
  creating := False;
end;

procedure TFarbdialog.FormCreate(Sender: TObject);
begin
  bitmap := tbitmap.Create;
  bitmap.Width := farbbild.Width;
  bitmap.Height := farbbild.Height;
  bitmap.canvas.draw(0,0,farbbild.picture.bitmap);
  swbitmap := tbitmap.Create;
  swbitmap.Width := swbild.Width;
  swbitmap.Height := swbild.Height;
  swbitmap.canvas.draw(0,0,swbild.picture.bitmap);
  oldx := 0;
  oldy := 0;
  zeichne_farbe_glyph(bhtuerkis, f_tuerkis);
  zeichne_farbe_glyph(bdtuerkis, clteal);
  zeichne_farbe_glyph(bhblau, clblue);
  zeichne_farbe_glyph(bdblau, f_blau);
  zeichne_farbe_glyph(bhgruen, cllime);
  zeichne_farbe_glyph(bdgruen, f_gruen);
  zeichne_farbe_glyph(bhrot, f_rot);
  zeichne_farbe_glyph(bdrot, clmaroon);
  zeichne_farbe_glyph(bhgelb, f_gelb);
  zeichne_farbe_glyph(bdgelb, clolive);
  zeichne_farbe_glyph(bhrosa, f_violett);
  zeichne_farbe_glyph(bdrosa, clpurple);
end;

procedure TFarbdialog.FormDestroy(Sender: TObject);
begin
  bitmap.Free;
  swbitmap.Free
end;

procedure TFarbdialog.zrotExit(Sender: TObject);
begin
  color := zrot.Value + zgruen.Value * 256 + zblau.Value * 65536;
end;

procedure TFarbdialog.zrotChange(Sender: TObject);
begin
  r := maximum(0,minimum(255,zrot.Value));
  if not creating then changecolor;
end;

procedure tfarbdialog.setcolor(ncolor: tcolor);
begin
  color := ncolor;
  farbauswahl.canvas.brush.color := color;
  farbauswahl.canvas.rectangle(0,0,farbauswahl.Width, farbauswahl.Height);
  r := getrvalue(color);
  g := getgvalue(color);
  b := getbvalue(color);
  zrot.Value := r;
  zgruen.Value := g;
  zblau.Value := b;
  checkcolor;
end;

procedure tfarbdialog.checkcolor;
begin
  bok.Enabled := color <> f_fast_schwarz;
end;

procedure tfarbdialog.changecolor;
begin
  farbfeld.canvas.draw(0,0,bitmap);
  swfeld.canvas.draw(0,0,swbitmap);
  color := b * 65536 + g * 256 + r;
  farbauswahlpaint(self);
  checkcolor;
end;

procedure TFarbdialog.zgruenChange(Sender: TObject);
begin
  g := maximum(0,minimum(255,zgruen.Value));
  if not creating then changecolor;
end;

procedure TFarbdialog.zblauChange(Sender: TObject);
begin
  b := maximum(0,minimum(255,zblau.Value));
  if not creating then changecolor;
end;

procedure TFarbdialog.bokClick(Sender: TObject);
begin
  color := zrot.Value + zgruen.Value * 256 + zblau.Value * 65536;
end;

procedure TFarbdialog.farbauswahlPaint(Sender: TObject);
begin
  farbauswahl.canvas.pen.color := color;
  farbauswahl.canvas.brush.color := color;
  farbauswahl.canvas.rectangle(0,0,farbauswahl.Width, farbauswahl.Height);
end;

procedure TFarbdialog.swfeldMouseDown(Sender: TObject;
  Button: TMouseButton; Shift: TShiftState; X, Y: Integer);
begin
  leftdown := button = mbleft;
  if button = mbleft then
  begin
    oldx := x;
    oldy := y;
    getcolor(swfeld, swbitmap, x, y);
  end;
end;

procedure TFarbdialog.swfeldMouseMove(Sender: TObject; Shift: TShiftState;
  X, Y: Integer);
begin
  if leftdown then
  begin
    oldx := x;
    oldy := y;
    getcolor(swfeld, swbitmap, x, y);
  end;
end;

procedure TFarbdialog.swfeldMouseUp(Sender: TObject; Button: TMouseButton;
  Shift: TShiftState; X, Y: Integer);
begin
  if button = mbleft then
  begin
    oldx := x;
    oldy := y;
    getcolor(swfeld, swbitmap, x, y);
    leftdown := False;
  end;
end;

procedure TFarbdialog.swfeldPaint(Sender: TObject);
begin
  swfeld.canvas.draw(0,0,swbitmap);
  getcolor(swfeld, swbitmap, oldx, oldy);
end;

procedure TFarbdialog.bfarbeclick(Sender: TObject);
begin
  farbauswahl.canvas.brush.color := tspeedbutton(Sender).glyph.canvas.pixels[2,2];
  farbauswahl.canvas.pen.color := tspeedbutton(Sender).glyph.canvas.pixels[2,2];
  farbauswahl.canvas.rectangle(0,0,farbauswahl.Width, farbauswahl.Height);
  setcolor(tspeedbutton(Sender).glyph.canvas.pixels[2,2]);
  color := zrot.Value + zgruen.Value * 256 + zblau.Value * 65536;
end;

end.