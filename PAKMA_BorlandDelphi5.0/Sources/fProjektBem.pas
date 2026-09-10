unit fProjektBem;

interface

uses
  Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
  StdCtrls, Buttons;

type
	TProjektBemerkungenForm = class(TForm)
		Label5: TLabel;
		mBemerkungen: TMemo;
		babbruch: TBitBtn;
		bok: TBitBtn;
		procedure FormShow(Sender: TObject);
    procedure bokClick(Sender: TObject);
	private
		Position_gesetzt: Boolean;
		{ Private-Deklarationen }
	public
		{ Public-Deklarationen }
	end;

var
	ProjektBemerkungenForm: TProjektBemerkungenForm;

implementation

uses pakmain, pakglob;

{$R *.DFM}

procedure TProjektBemerkungenForm.FormShow(Sender: TObject);
begin
	if not position_gesetzt then
	begin
		position_gesetzt := True;
		left := (pakmaform.Width - Width) div 2 + pakmaform.left;
		top := (pakmaform.Height - Height) div 2 + pakmaform.top;
	end;
	if FileExists(td+'\Bemerkungen.txt') then	mBemerkungen.Lines.LoadFromFile(td+'\Bemerkungen.txt')
	else mBemerkungen.Clear;
	mBemerkungen.ReadOnly := not Pakmaform.entwicklungsmodus;
	if Pakmaform.entwicklungsmodus then Caption := 'Projekt-Bemerkungen editieren' else Caption := 'Projekt-Bemerkungen ansehen';
end;

procedure TProjektBemerkungenForm.bokClick(Sender: TObject);
begin
	if Pakmaform.entwicklungsmodus then
	begin
		glob_changed := True;
		mBemerkungen.Lines.SaveToFile(td+'\Bemerkungen.txt');
	end;
end;

end.
