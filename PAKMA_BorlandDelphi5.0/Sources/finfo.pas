unit finfo;

interface

uses
  Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
  StdCtrls, Buttons, ExtCtrls;

type
  Thaupt_info = class(TForm)
    Label1: TLabel;
    Panel1: TPanel;
    Label2: TLabel;
    Label3: TLabel;
    Label4: TLabel;
    Label5: TLabel;
    Label6: TLabel;
    Label7: TLabel;
    Panel2: TPanel;
    Label8: TLabel;
    Label9: TLabel;
    Label10: TLabel;
    Label11: TLabel;
    Label14: TLabel;
    Panel3: TPanel;
    ldatum: TLabel;
    bok: TBitBtn;
    ipakma: TImage;
    lversion: TLabel;
    label15: TLabel;
    Panel4: TPanel;
    lbetriebssystem: TLabel;
    pEvaluation: TPanel;
    lEvaluation: TLabel;
    Label13: TLabel;
    Label16: TLabel;
    Label12: TLabel;
    Label17: TLabel;
    procedure FormShow(Sender: TObject);
  private
    { Private-Deklarationen }
  public
    { Public-Deklarationen }
  end;

var
  haupt_info: Thaupt_info;

implementation

uses pakglob, pakmain, msutils, paksave;

{$R *.DFM}

procedure Thaupt_info.FormShow(Sender: TObject);
var
	datum: tdatetime;
begin
	left := (pakmaform.Width - Width) div 2 + pakmaform.left;
	top := (pakmaform.Height - Height) div 2 + pakmaform.top;
	Caption := 'Info über ' + PAKMAName;
	pEvaluation.Visible := cEvaluation;
	lEvaluation.Caption := PAKMAName + ' ist eine bis zum ' + cEvaluationDateString + ' zeit- lich beschränkte Version, bei der das Speichern von Projekten nicht möglich ist. Die Vollversion kann bezogen werden:';
	lversion.Caption := PAKMAName + ' - Version ' + strr(pakma_version, 2) + ' Build ' + stri(pakma_build);
	datum := filedatetodatetime(fileage(paramstr(0)));
	ldatum.Caption := {$ifdef fra}' en '{$else}{$ifdef usa}' on '{$else}' am '{$endif}{$endif} + datetostr(datum) + {$ifdef fra}' à '{$else}{$ifdef usa}' at '{$else}' um '{$endif}{$endif} +
		timetostr(datum) + {$ifdef fra}' Heures '{$else}{$ifdef usa}'  '{$else}' Uhr'{$endif}{$endif};;
	if betriebssystem.dwPlatformId = ver_platform_win32_nt then
	begin
		lbetriebssystem.Caption := 'Windows NT/XP/2000 - Version ' + stri(betriebssystem.dwMajorVersion) + '.' + stri(betriebssystem.dwMinorVersion) + ' ' + strpas(betriebssystem.szCSDVersion);
	end
	else
	begin
		lbetriebssystem.Caption := 'Windows 95/98/ME - Version ' + stri(betriebssystem.dwMajorVersion) + '.' + stri(betriebssystem.dwMinorVersion) + ' ' + strpas(betriebssystem.szCSDVersion);
	end;
end;

end.