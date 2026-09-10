unit fstempel;

interface

uses
  Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
  StdCtrls, Buttons, ExtCtrls, Spin;

type
  Td_stempeln = class(TForm)
    bok: TBitBtn;
    babbruch: TBitBtn;
    cid_stempeln_ein: TCheckBox;
    Label1: TLabel;
    cid_stempelschritt: TSpinEdit;
    procedure FormShow(Sender: TObject);
  private
    { Private-Deklarationen }
  public
    nschritt: Integer;
    { Public-Deklarationen }
  end;

var
  d_stempeln: Td_stempeln;

implementation

uses pakmain;

{$R *.DFM}

procedure Td_stempeln.FormShow(Sender: TObject);

(*		PROCEDURE setschritt(ein:tcombobox; var schritt:integer);
		VAR tempstring : string;
		i,j:integer;
		bereitsgewaehlt:boolean;
		begin
		 bereitsgewaehlt:=false;
		 j:=1;
		 for i:=1 to 10 do
			 begin
			 str(j,tempstring);
			 ein.items.add(tempstring);
			 if j=schritt then
					begin
						ein.itemindex:=ein.items.indexof(tempstring);
						bereitsgewaehlt:=true;
					end;
			 j:=j*2;
			 end;
		 if not(bereitsgewaehlt) then
			 begin
			 str(schritt,tempstring);
			 ein.items.add(tempstring);
			 ein.itemindex:=ein.items.indexof(tempstring);
			 end;
		 end;*)

begin
  left := (pakmaform.Width - Width) div 2 + pakmaform.left;
  top := (pakmaform.Height - Height) div 2 + pakmaform.top;
  //	setschritt(cid_Stempelschritt,nschritt);
  cid_stempelschritt.Value := nschritt;
end;

end.