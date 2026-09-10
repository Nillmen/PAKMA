unit fstrtbmp;

interface

uses
	Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
  ExtCtrls, jpeg, StdCtrls;

const
  anfangs_wartezeit = 6000;{&SB14: neu}

  anfangs_netzwerk_wartezeit = 2000;{&SB69: neu}

type
	Tbmpdialog = class(TForm)
		timer: TTimer;
    pBitmap: TPanel;
		splash: TImage;
    lEvaluation: TLabel;
    pEvaluation: TPanel;
		procedure timerTimer(Sender: TObject);
		procedure FormShow(Sender: TObject);
		procedure splashClick(Sender: TObject);
    procedure FormCreate(Sender: TObject);
	private
		{ Private-Deklarationen }
	public
		{ Public-Deklarationen }
	end;

var
	bmpdialog: Tbmpdialog;

implementation

uses pakmain, pakglob;

{$R *.DFM}

procedure Tbmpdialog.timerTimer(Sender: TObject);
begin
	Timer.Enabled := False;
	Pakmaform.WarteAufBMPDialog := False;
	modalresult := mrOk;
	Close;
end;

procedure Tbmpdialog.FormShow(Sender: TObject);
begin
	left := (screen.Width - Width) div 2;
	top := (screen.Height - Height) div 2;
	if cEvaluation then timer.interval := 5000 else
	begin
		if netz then timer.interval := anfangs_netzwerk_wartezeit
		else timer.interval := anfangs_wartezeit;
	end;
	timer.Enabled := True;
end;

procedure Tbmpdialog.splashClick(Sender: TObject);
begin
	if cEvaluation then exit;
	timer.Enabled := False;
	timertimer(self);
end;

procedure Tbmpdialog.FormCreate(Sender: TObject);
begin
	lEvaluation.Visible := cEvaluation;
	pEvaluation.Visible := cEvaluation;
	if cEvaluation then
	begin
		lEvaluation.Caption := 'Demo bis ' + cEvaluationDateString;
		ClientHeight := pBitmap.Height + pEvaluation.Height;
	end
	else ClientHeight := pBitmap.Height;
end;

end.
