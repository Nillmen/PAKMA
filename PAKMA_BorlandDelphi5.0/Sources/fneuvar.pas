unit fneuvar;

interface

uses
  Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
  StdCtrls, Buttons;

type
  Tnew_var = class(TForm)
    Label1: TLabel;
    eid_var: TEdit;
    Label2: TLabel;
    eid_formula: TEdit;
    Label3: TLabel;
    bok: TBitBtn;
    babbruch: TBitBtn;
    procedure eid_varChange(Sender: TObject);
    procedure FormShow(Sender: TObject);
    procedure bokClick(Sender: TObject);
  private
    { Private-Deklarationen }
	public
		mode : (mNeu, mEditieren);
		{ Public-Deklarationen }
	end;

var
	new_var: Tnew_var;

implementation

uses msutils, pakglob, pakmain;

{$R *.DFM}

procedure Tnew_var.eid_varChange(Sender: TObject);
begin
	bok.Enabled := (eid_var.Text <> '') and (eid_formula.Text <> '');
end;

procedure Tnew_var.FormShow(Sender: TObject);
begin
	left := (pakmaform.Width - Width) div 2 + pakmaform.left;
	top := (pakmaform.Height - Height) div 2 + pakmaform.top;
	case mode of
		mNeu:
		begin
			Caption := 'Neue Variable definieren';
			eid_var.Enabled := True;
			eid_var.Text := '';
			eid_formula.Text := '';
			eid_var.SetFocus;
		end;
		mEditieren:
		begin
			Caption := 'Selbstdefinierte Variable editieren';
			eid_var.Enabled := False;
		end;
	end;
end;

procedure Tnew_var.bokClick(Sender: TObject);
var
	Source: textfile;
	line, n: shortstring;
	c: Integer;
	exists: Boolean;
	Name: shortstring;
begin
	if mode = mNeu then
	begin
		Name := copy(eid_var.Text, 1,entry);
		assignfile(Source, range_datfile);
		reset(Source);
		for c := 1 to 4 do readln(Source, line);
		exists := False;
		while not EOF(Source) and not exists do
		begin
			for c := 1 to 3 do readln(Source, line);
			n := gross(trim(COPY(line, 1,entry)));
			if pos('=', n) > 0 then n := COPY(n, 1,pos('=', n) - 1);
			exists := gross(trim(Name)) = trim(n);
		end;
		closefile(Source);
		if exists then
		begin
			Messagedlg({$ifdef usa}'A Variable with this Name allready exists!'{$else}
				{$ifdef fra}'Une Variable de ce nom existe déjà!'
				{$else}'Mindestens eine Variable mit dem Namen ' + trim(Name) + ' existiert bereits! Damit das Projekt fehlerfrei gestartet werden kann, müssen alle Variablennamen eindeutig sein.'{$endif}{$endif},
				mtInformation, [mbOK], 0);
		end;
	end;
end;

end.