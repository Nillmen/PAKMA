unit fneueelemente;

interface

uses
  Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
  ImgList, StdCtrls, Buttons, ExtCtrls;

type
  Tneueelementeform = class(TForm)
    blinie: TSpeedButton;
    brechteck: TSpeedButton;
    bdreieck: TSpeedButton;
    bkreis: TSpeedButton;
    bvektor: TSpeedButton;
    bbreitpfeil: TSpeedButton;
    bfeder: TSpeedButton;
    bbitmap: TSpeedButton;
    bbenutzerbitmap: TSpeedButton;
		buhr: TSpeedButton;
    btext: TSpeedButton;
    brechteckkette: TSpeedButton;
    breihenvektor: TSpeedButton;
    Bevel1: TBevel;
    bUebersicht: TSpeedButton;
    Bevel2: TBevel;
    bGrossanzeige: TSpeedButton;
    bGraphendarstellung: TSpeedButton;
    bBalkendarstellung: TSpeedButton;
    bZeigerinstrument: TSpeedButton;
    bskala: TSpeedButton;
    bVideo: TSpeedButton;
    procedure FormShow(Sender: TObject);
    procedure blinieClick(Sender: TObject);
    procedure brechteckClick(Sender: TObject);
    procedure bdreieckClick(Sender: TObject);
    procedure bkreisClick(Sender: TObject);
    procedure bvektorClick(Sender: TObject);
    procedure bbreitpfeilClick(Sender: TObject);
    procedure bfederClick(Sender: TObject);
    procedure bbitmapClick(Sender: TObject);
    procedure bbenutzerbitmapClick(Sender: TObject);
    procedure buhrClick(Sender: TObject);
    procedure btextClick(Sender: TObject);
    procedure brechteckketteClick(Sender: TObject);
    procedure breihenvektorClick(Sender: TObject);
    procedure FormCreate(Sender: TObject);
    procedure bUebersichtClick(Sender: TObject);
		procedure bGrossanzeigeClick(Sender: TObject);
    procedure bGraphendarstellungClick(Sender: TObject);
    procedure bBalkendarstellungClick(Sender: TObject);
    procedure bZeigerinstrumentClick(Sender: TObject);
    procedure bskalaClick(Sender: TObject);
    procedure bVideoClick(Sender: TObject);
  private
    position_gesetzt: Boolean;
    procedure Editieren;
    { Private-Deklarationen }
  public
    procedure update;
    { Public-Deklarationen }
  end;

var
  neueelementeform: Tneueelementeform;

implementation

uses pakmain, pakconst, pakglob, fpakout;

{$R *.DFM}

procedure Tneueelementeform.FormShow(Sender: TObject);
begin
  if not position_gesetzt then
  begin
    position_gesetzt := True;
		left := pakmaform.left + 4;
    top := pakmaform.top + pakmaform.Height - pakmaform.clientheight + pakmaform.StatusBar.Height + 6;
  end;
end;

procedure tneueelementeform.update;
var
	state, stateUebersicht: Boolean;
begin
	if not closeall then
	begin
		state := (pakmaform.activemdichild <> NIL) and (pakmaform.activemdichild.ClassName = 'Tgedit') and PEbene(TGEdit(Pakmaform.ActiveMDIChild).Ebenen.Items[TGEdit(Pakmaform.ActiveMDIChild).AktiveEbene]).Daten.Sichtbar and (HKern = 0) and (Pakmaform.Sperre_Eingaben = seKeine);
		stateUebersicht := (pakmaform.activemdichild <> NIL) and (pakmaform.activemdichild.ClassName = 'Tgedit') and (HKern = 0) and (Pakmaform.Sperre_Eingaben = seKeine);
    bGrossanzeige.Enabled := state;
    bGraphendarstellung.Enabled := state;
    bBalkendarstellung.Enabled := state;
    bZeigerinstrument.Enabled := state;
		blinie.Enabled := state;
    brechteck.Enabled := state;
    bdreieck.Enabled := state;
    bkreis.Enabled := state;
		bvektor.Enabled := state;
		bbreitpfeil.Enabled := state;
		bfeder.Enabled := state;
		bbitmap.Enabled := state;
		bbenutzerbitmap.Enabled := state;
		buhr.Enabled := state;
		btext.Enabled := state;
		bskala.Enabled := state;
		bvideo.Enabled := state;
		brechteckkette.Enabled := state;
		breihenvektor.Enabled := state;
		bUebersicht.Enabled := stateUebersicht;


		blinie.AllowAllUp := screen.cursor = crdefault;
		blinie.down := screen.cursor = cur_linie;
		brechteck.down := screen.cursor = cur_rechteck;
		bdreieck.down := screen.cursor = cur_dreieck;
		bkreis.down := screen.cursor = cur_kreis;
		bvektor.down := screen.cursor = cur_vektor;
//		bbreitpfeil.down := screen.cursor = cur_pfeil;
		bbreitpfeil.down := screen.cursor = cur_pfeil;
		bfeder.down := screen.cursor = cur_feder;
		bbitmap.down := screen.cursor = cur_bitmap;
		bbenutzerbitmap.down := screen.cursor = cur_benutzer_bitmap;
		buhr.down := screen.cursor = cur_uhr;
		btext.down := screen.cursor = cur_text;
		bskala.down := screen.cursor = cur_skala;
		bvideo.down := screen.cursor = cur_video;
		brechteckkette.down := screen.cursor = cur_widerstandkette;
		breihenvektor.down := screen.cursor = cur_vektor_reihe;
  end;
  if pakmaform.ausgaben.Count = 0 then hide;
end;

procedure Tneueelementeform.blinieClick(Sender: TObject);
begin
	Editieren;
  pakmaform.mlinieclick(self);
end;

procedure Tneueelementeform.brechteckClick(Sender: TObject);
begin
	Editieren;
	pakmaform.mrechteckclick(self);
end;

procedure Tneueelementeform.bdreieckClick(Sender: TObject);
begin
	Editieren;
  pakmaform.mdreieckclick(self);
end;

procedure Tneueelementeform.bkreisClick(Sender: TObject);
begin
	Editieren;
	pakmaform.mkreisclick(self);
end;

procedure Tneueelementeform.bvektorClick(Sender: TObject);
begin
	Editieren;
  pakmaform.mvektorclick(self);
end;

procedure Tneueelementeform.bbreitpfeilClick(Sender: TObject);
begin
	Editieren;
  pakmaform.mbreitpfeilclick(self);
end;

procedure Tneueelementeform.bfederClick(Sender: TObject);
begin
	Editieren;
  pakmaform.mfederclick(self);
end;

procedure Tneueelementeform.bbitmapClick(Sender: TObject);
begin
	Editieren;
  pakmaform.mbitmapclick(self);
end;

procedure Tneueelementeform.bbenutzerbitmapClick(Sender: TObject);
begin
	Editieren;
  pakmaform.mbenutzerdefiniertesbitmapclick(self);
end;

procedure Tneueelementeform.buhrClick(Sender: TObject);
begin
	Editieren;
  pakmaform.muhrclick(self);
end;

procedure Tneueelementeform.btextClick(Sender: TObject);
begin
	Editieren;
	pakmaform.mtextclick(self);
end;

procedure Tneueelementeform.brechteckketteClick(Sender: TObject);
begin
	Editieren;
  pakmaform.mrechteckketteclick(self);
end;

procedure Tneueelementeform.breihenvektorClick(Sender: TObject);
begin
	Editieren;
  pakmaform.mreihenvektorclick(self);
end;

procedure TNeueElementeform.Editieren;
begin
	if not Aendern_gr then Pakmaform.mEditieren_grClick(Self);
	if not TGEdit(Pakmaform.ActiveMDIChild).Aendern then Pakmaform.mEditierenClick(Self);
end;

procedure Tneueelementeform.FormCreate(Sender: TObject);
begin
  Width := 46;
end;

procedure Tneueelementeform.bUebersichtClick(Sender: TObject);
begin
	Editieren;
	Pakmaform.mAnimationselementeUebersichtClick(Self);
end;

procedure Tneueelementeform.bGrossanzeigeClick(Sender: TObject);
begin
	Editieren;
  Pakmaform.mGrossanzeigeClick(Self);
end;

procedure Tneueelementeform.bGraphendarstellungClick(Sender: TObject);
begin
	Editieren;
  Pakmaform.mGraphendarstellungClick(Self);
end;

procedure Tneueelementeform.bBalkendarstellungClick(Sender: TObject);
begin
	Editieren;
  Pakmaform.mBalkendarstellungClick(Self);
end;

procedure Tneueelementeform.bZeigerinstrumentClick(Sender: TObject);
begin
	Editieren;
	Pakmaform.mZeigerinstrumentClick(Self);
end;

procedure Tneueelementeform.bskalaClick(Sender: TObject);
begin
	Editieren;
	pakmaform.mskalaclick(self);
end;

procedure Tneueelementeform.bVideoClick(Sender: TObject);
begin
	Editieren;
	pakmaform.mvideoclick(self);
end;

end.