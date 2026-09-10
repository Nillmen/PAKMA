unit feigengraph;

interface

uses
  Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
	Grids, ExtCtrls, StdCtrls, Buttons, Spin, ImgList;

type
  Tgrapheneigenschaftenform = class(TForm)
    lname: TLabel;
    ename: TEdit;
    Bevel3: TBevel;
    sggraphen: TStringGrid;
    bneu: TSpeedButton;
    bloeschen: TSpeedButton;
    bok: TBitBtn;
    babbruch: TBitBtn;
    ballesloeschen: TSpeedButton;
    causwahl: TCheckBox;
    crechtswert: TComboBox;
    chochwert: TComboBox;
    cfarbe: TComboBox;
    ctyp: TComboBox;
    GroupBox1: TGroupBox;
    crechtswertachse: TCheckBox;
    chochwertachse: TCheckBox;
    GroupBox2: TGroupBox;
    Label6: TLabel;
    ebreite: TSpinEdit;
    Label10: TLabel;
    ehoehe: TSpinEdit;
    iltypennormal: TImageList;
    iltypenauswahl: TImageList;
    bBereichsgrenzen: TButton;
    procedure enameChange(Sender: TObject);
    procedure FormResize(Sender: TObject);
    procedure sggraphenSelectCell(Sender: TObject; ACol, ARow: Integer;
      var CanSelect: Boolean);
    procedure FormShow(Sender: TObject);
    procedure sggraphenTopLeftChanged(Sender: TObject);
    procedure cfarbeDrawItem(Control: TWinControl; Index: Integer;
      Rect: TRect; State: TOwnerDrawState);
    procedure cfarbeChange(Sender: TObject);
		procedure sggraphenDrawCell(Sender: TObject; ACol, ARow: Integer;
			Rect: TRect; State: TGridDrawState);
		procedure ctypChange(Sender: TObject);
		procedure ctypDrawItem(Control: TWinControl; Index: Integer;
			Rect: TRect; State: TOwnerDrawState);
		procedure causwahlClick(Sender: TObject);
		procedure FormCreate(Sender: TObject);
		procedure bneuClick(Sender: TObject);
		procedure bloeschenClick(Sender: TObject);
		procedure ballesloeschenClick(Sender: TObject);
		procedure crechtswertChange(Sender: TObject);
		procedure chochwertChange(Sender: TObject);
		procedure sggraphenMouseDown(Sender: TObject; Button: TMouseButton;
			Shift: TShiftState; X, Y: Integer);
		procedure FormDestroy(Sender: TObject);
		procedure bokClick(Sender: TObject);
		procedure crechtswertachseClick(Sender: TObject);
		procedure chochwertachseClick(Sender: TObject);
    procedure babbruchClick(Sender: TObject);
    procedure FormClose(Sender: TObject; var Action: TCloseAction);
    procedure bBereichsgrenzenClick(Sender: TObject);
	private
		funktionspfeil_bmp_invers: tbitmap;
		position_gesetzt, nicht_update: boolean;
		procedure setvisible(state: Boolean);
		{ Private-Deklarationen }
  public
    parent_graph: pointer;
    { Public-Deklarationen }
  end;

var
  grapheneigenschaftenform: Tgrapheneigenschaftenform;

implementation

uses pakmain, fpakout, elemente, msutils, ffarbe, pakglob, pakgraf, fpakrang,
	febenen, fneueelemente, anielemuebersicht;

{$R *.DFM}

procedure Tgrapheneigenschaftenform.enameChange(Sender: TObject);
var 
  zaehler1, zaehler2: Longint;
  exists: Boolean;
begin
  exists := ename.Text = '';
  for zaehler1 := 0 to pakmaform.ausgaben.Count - 1 do for zaehler2 := 0 to tgedit(pakmaform.ausgaben.items[zaehler1]).liste.Count - 1 do
      if (pelement(tgedit(pakmaform.ausgaben.items[zaehler1]).liste.items[zaehler2]).Name = ename.Text) and (pelement(tgedit(pakmaform.ausgaben.items[zaehler1]).liste.items[zaehler2]) <> parent_graph) then
        exists := True;
  if exists then lname.font.color := clred 
  else lname.font.color := clwindowtext;
  bok.Enabled := not exists;
end;

procedure Tgrapheneigenschaftenform.FormResize(Sender: TObject);
var 
  breite: Integer;
begin
  bok.left := clientwidth div 2 - 82;
  babbruch.left := clientwidth div 2 + 8;
  with sggraphen do
  begin
    if rowcount - 1 > visiblerowcount then breite := sggraphen.Width - colwidths[0] - colwidths[2] - colwidths[4] - colwidths[5] - 26 
    else breite := sggraphen.Width - colwidths[0] - colwidths[2] - colwidths[4] - colwidths[5] - 10;
    colwidths[1] := trunc(breite / 2);
    colwidths[3] := round(breite / 2);
    crechtswert.left := causwahl.left + ColWidths[0] - 3;
    crechtswert.Width := ColWidths[1];
    chochwert.left := crechtswert.left + ColWidths[1] + ColWidths[2] + 2;
    chochwert.Width := ColWidths[3];
    ctyp.left := chochwert.left + ColWidths[3] + 1;
    ctyp.Width := ColWidths[4];
    cfarbe.left := ctyp.left + ColWidths[4] + 1;
    cfarbe.Width := ColWidths[5];
  end;
  sggraphenTopLeftChanged(self);
end;

procedure Tgrapheneigenschaftenform.sggraphenSelectCell(Sender: TObject;
  ACol, ARow: Integer; var CanSelect: Boolean);
var 
  top: Integer;
  tempgridrect: tgridrect;
begin
  tempgridrect.left := 0;
  tempgridrect.top := arow;
  tempgridrect.right := 5;
  tempgridrect.bottom := arow;
  sggraphen.selection := tempgridrect;
  top := sggraphen.CellRect(acol, arow).top + sggraphen.top + 2;
  if (top + 23 <= sggraphen.top + sggraphen.Height) and (top >= sggraphen.top + sggraphen.DefaultRowHeight + 3) and (sggraphen.toprow <= arow) and (sggraphen.toprow + sggraphen.VisibleRowCount >= arow) then
  begin
    causwahl.top := top + 4;
    causwahl.Checked := Boolean(vali(sggraphen.cells[0,arow]));
    crechtswert.top := top;
    crechtswert.ItemIndex := maximum(0,crechtswert.items.indexof(sggraphen.cells[1,arow]));
    chochwert.top := top;
    chochwert.ItemIndex := maximum(0,chochwert.items.indexof(sggraphen.cells[3,arow]));
    ctyp.top := top;
    ctyp.ItemIndex := maximum(0,ctyp.items.indexof(sggraphen.cells[4,arow]));
    cfarbe.top := top;
    cfarbe.ItemIndex := getfarbnr(vali(sggraphen.cells[5,arow]));
    setvisible(True);
  end
  else setvisible(False);
end;

procedure Tgrapheneigenschaftenform.FormShow(Sender: TObject);
var
	pz: Longint;
	Source: textfile;
	i: Integer;
	line, xvar, yvar, temp, str, varname, typ, farbe, neuefarbe: shortstring;
	c, anzahl, Zaehler, Zaehler2: Integer;
	tempgridrect: tgridrect;
	canselect, AutoSkalierung: Boolean;
	Daten: TBereichsgrenzenDaten;
	sgGrenzen: TStringGrid;
begin
	nicht_update := true;
	if not position_gesetzt then
	begin
    position_gesetzt := True;
	  left := (pakmaform.Width - Width) div 2 + pakmaform.left;
	  top := (pakmaform.Height - Height) div 2 + pakmaform.top;
  end;

  crechtswert.Clear;
  chochwert.Clear;
  crechtswert.items.add('[ konstant ]');
  chochwert.items.add('[ konstant ]');
  assignfile(Source, range_wrkfile);
  {$I-} reset(Source);{$I+}
  if ioresult = 0 then
  begin
    readln(Source, line);
    while not EOF(Source) do
    begin
      readln(Source, line);
      varname := getonlyvarname(COPY(line, 1,entry));
      crechtswert.items.add(trim(varname));
      chochwert.items.add(trim(varname));
    end;
    closefile(Source);
  end;
  crechtswert.ItemIndex := 0;
  chochwert.ItemIndex := 0;
  ctyp.ItemIndex := 0;
	cfarbe.ItemIndex := 0;

  tempgridrect.left := 0;
  tempgridrect.top := -1;
  tempgridrect.right := 5;
  tempgridrect.bottom := -1;
  sggraphen.selection := tempgridrect;
  setvisible(False);
	sggraphen.Enabled := False;
  sggraphen.rowcount := 1;
  if Checkfile(graphdat_file) then
  begin
    i := 0;
    c := 0;
		anzahl := 0;
    assignfile(Source, graphdat_file);
    {$I-} reset(Source);{$I+}
    if ioresult = 0 then
    begin
      while not EOF(Source) do
      begin
        readln(Source, line);
        INC(i);
        temp := COPY(line, 1,entry);
        xvar := lowercase(trim(temp));
        if xvar = '' then xvar := '[ konstant ]';
        temp := COPY(line, entry + 1,entry);
        yvar := lowercase(trim(temp));
        if yvar = '' then yvar := '[ konstant ]';
        temp := COPY(line, entry * 2 + 1,entry);
        typ := lowercase(trim(temp));
        temp := COPY(line, entry * 3 + 1,entry);
        farbe := lowercase(trim(temp));
        temp := COPY(line, entry * 5 + 1,entry);
        neuefarbe := lowercase(trim(temp));

        if not ((xvar = '[ konstant ]') and (yvar = '[ konstant ]')) then
        begin
					sggraphen.Enabled := True;
          sggraphen.rowcount := sggraphen.rowcount + 1;
          sggraphen.FixedRows := 1;
          sggraphen.toprow := 1;
          tempgridrect.left := 0;
					tempgridrect.top := 1;
          tempgridrect.right := 5;
          tempgridrect.bottom := 1;
					sggraphen.selection := tempgridrect;
					sggraphen.cells[0,sggraphen.rowcount - 1] := stri(Integer(pgrafenfenster(parent_graph)^.eigen.graphauswahl[i]));
          sggraphen.cells[1,sggraphen.rowcount - 1] := xvar;
          sggraphen.cells[3,sggraphen.rowcount - 1] := yvar;
          sggraphen.cells[4,sggraphen.rowcount - 1] := typ;
					if neuefarbe = '' then sggraphen.cells[5,sggraphen.rowcount - 1] := stri(getfarbe(cfarbe.items.indexof(farbe)))
          else sggraphen.cells[5,sggraphen.rowcount - 1] := neuefarbe;
        end;
      end;
      closefile(Source);
		end;
		if sggraphen.rowcount > 1 then
		begin
			sggraphenSelectCell(self, 0,1,canselect);
		end;
	end;
	with pgrafenfenster(parent_graph)^ do
	begin
		ename.Text := pgrafenfenster(parent_graph).Name;
		enamechange(self);

		sgGrenzen := TStringGrid.Create(Self);
		read_datfile(nil, Daten, sgGrenzen);
		AutoSkalierung := True;
		anzahl := 0;
		for Zaehler := 1 to pakgraf.Max do if Graf_Data[Zaehler].Status then
		begin
			inc(anzahl);
			for Zaehler2 := 1 to sgGrenzen.RowCount - 1 do if Gross(Trim(sgGrenzen.Cells[0, Zaehler2])) = Gross(Trim(Graf_Data[Zaehler].xBez)) then
				if Daten.AutoSkalierung[Zaehler2] mod 128 = 0 then AutoSkalierung := False;
		end;
		crechtswertachse.Checked := AutoSkalierung and (anzahl > 0);
		AutoSkalierung := True;
		anzahl := 0;
		for Zaehler := 1 to pakgraf.Max do if Graf_Data[Zaehler].Status then
		begin
		inc(anzahl);
			for Zaehler2 := 1 to sgGrenzen.RowCount - 1 do if Gross(Trim(sgGrenzen.Cells[0, Zaehler2])) = Gross(Trim(Graf_Data[Zaehler].yBez)) then
				if Daten.AutoSkalierung[Zaehler2] mod 128 = 0 then AutoSkalierung := False;
		end;
		chochwertachse.Checked := AutoSkalierung and (anzahl > 0);
		ebreite.Value := endpos.x - startpos.x + 1;
		ehoehe.Value := endpos.y - startpos.y + 1;
	end;

	Constraints.MaxHeight := 227 + Height - ClientHeight - 27 + (sgGraphen.RowCount - 1) * (sgGraphen.DefaultRowHeight + 1);
	if sgGraphen.RowCount = 1 then
	begin
		sgGraphen.RowCount := 2;
		sgGraphen.FixedRows := 1;
		sgGraphen.ScrollBars := ssNone;
		Constraints.MinHeight := 227 + Height - ClientHeight - 27;
		bneuClick(Self);
	end
	else
	begin
		sgGraphen.ScrollBars := ssVertical;
		Constraints.MinHeight := 227 + Height - ClientHeight - 27 + sgGraphen.DefaultRowHeight + 1;
	end;
	Height := Maximum(Height, 337);
	bneu.Enabled := sggraphen.rowcount < pakgraf.max;
	bloeschen.Enabled := sggraphen.rowcount > 1;
	ballesloeschen.Enabled := sggraphen.rowcount > 1;
	formresize(self);
	nicht_update := false;
end;

procedure Tgrapheneigenschaftenform.sggraphenTopLeftChanged(Sender: TObject);
var
	canselect: Boolean;
begin
	sggraphenselectcell(self, sggraphen.selection.left, sggraphen.selection.top, canselect);
end;

procedure Tgrapheneigenschaftenform.setvisible(state: Boolean);
begin
	causwahl.Visible := state;
	crechtswert.Visible := state;
	chochwert.Visible := state;
	cfarbe.Visible := state;
	ctyp.Visible := state;
end;

procedure Tgrapheneigenschaftenform.cfarbeDrawItem(Control: TWinControl;
  Index: Integer; Rect: TRect; State: TOwnerDrawState);
begin
	with cfarbe.canvas do
	begin
    pen.style := pssolid;
		if odselected in state then
    begin
      pen.color := clhighlight;
      brush.color := clhighlight;
    end
    else
		begin
      pen.color := clwindow;
      brush.color := clwindow;
    end;
    rectangle(rect);

    pen.color := clblack;
    if index < 8 then
    begin
      case index of
        0: brush.color := f_schwarz;
        1: brush.color := f_weiss;
        2: brush.color := f_blau;
        3: brush.color := f_rot;
        4: brush.color := f_gruen;
        5: brush.color := f_gelb;
        6: brush.color := f_tuerkis;
        7: brush.color := f_violett;
      end;
			rectangle(rect.left + 2,rect.top + 2,rect.right - 2,rect.bottom - 2);
		end
    else
		begin
      if not (odcomboboxedit in state) then TextOut(rect.left + 2,rect.top + 2,cfarbe.items[8])
      else
      begin
        brush.color := vali(sggraphen.cells[5,sggraphen.selection.top]);
        rectangle(rect.left + 2,rect.top + 2,rect.right - 2,rect.bottom - 2);
      end;
    end;
    pen.color := clblack;
    brush.color := clblack;
  end;
end;

procedure Tgrapheneigenschaftenform.cfarbeChange(Sender: TObject);
var 
  zaehler: Integer;
begin
  if cfarbe.ItemIndex = 8 then
  begin
    farbdialog.Caption := 'Farbe für ' + crechtswert.Text + ' -> ' + chochwert.Text;
    farbdialog.color := vali(sggraphen.cells[5,sggraphen.selection.top]);
    if farbdialog.showmodal = mrOk then sggraphen.cells[5,sggraphen.selection.top] := stri(farbdialog.color);
    cfarbe.ItemIndex := getfarbnr(farbdialog.color);
  end
  else sggraphen.cells[5,sggraphen.selection.top] := stri(getfarbe(cfarbe.ItemIndex));
end;

procedure Tgrapheneigenschaftenform.sggraphenDrawCell(Sender: TObject;
	ACol, ARow: Integer; Rect: TRect; State: TGridDrawState);
begin
  sggraphen.canvas.brush.style := bssolid;
  sggraphen.canvas.pen.style := pssolid;
  sggraphen.canvas.font.color := clblack;
  if (arow = 0) or ((sggraphen.toprow <= arow) and (sggraphen.toprow + sggraphen.VisibleRowCount >= arow)) then case acol of
      0:
      begin
        if arow = 0 then
        begin
          if sggraphen.rowcount > 1 then sggraphen.canvas.brush.color := clbtnface 
          else sggraphen.canvas.brush.color := clwindow;
          sggraphen.Canvas.BrushCopy(classes.rect(rect.left + 4,rect.top + 4,rect.left + 16,rect.top + 16), haekchen_bmp, classes.rect(0,0,12,12), clwhite);
        end
        else
        begin
          if gdselected in state then
          begin
            sggraphen.canvas.brush.color := clhighlight;
            sggraphen.canvas.pen.color := clhighlight;
          end
          else
          begin
            sggraphen.canvas.brush.color := clwindow;
            sggraphen.canvas.pen.color := clwindow;
					end;
					sggraphen.canvas.rectangle(rect.left, rect.top, rect.left + 20,rect.top + 20);
          if Boolean(vali(sggraphen.cells[acol, arow])) then sggraphen.Canvas.BrushCopy(classes.rect(rect.left + 4,rect.top + 4,rect.left + 16,rect.top + 16), haekchen_bmp, classes.rect(0,0,12,12), clwhite)
					else
          begin
            sggraphen.canvas.brush.color := clwhite;
            sggraphen.canvas.pen.color := clwhite;
            sggraphen.canvas.rectangle(rect.left + 4,rect.top + 4,rect.left + 16,rect.top + 16);
          end;
        end;
      end;
      1: if arow <> 0 then
        begin
          sggraphen.canvas.brush.color := clwindow;
          sggraphen.canvas.pen.color := clwindow;
          sggraphen.canvas.rectangle(rect);
          sggraphen.canvas.textout(rect.left + 4,rect.top + 4,sggraphen.cells[acol, arow]);
        end;
      2:
      begin
        if (arow = 0) and (sggraphen.rowcount > 1) then
        begin
          sggraphen.canvas.brush.color := clbtnface;
          sggraphen.Canvas.BrushCopy(classes.rect(rect.left, rect.top, rect.left + 21,rect.top + 21), funktionspfeil_bmp, classes.rect(0,0,21,21), clwhite);
        end
        else
        begin
          if gdselected in state then
					begin
						sggraphen.canvas.brush.color := clhighlight;
            sggraphen.Canvas.BrushCopy(classes.rect(rect.left, rect.top, rect.left + 21,rect.top + 21), funktionspfeil_bmp_invers, classes.rect(0,0,21,21), clblack);
					end
          else
          begin
            sggraphen.canvas.brush.color := clwindow;
            sggraphen.Canvas.BrushCopy(classes.rect(rect.left, rect.top, rect.left + 21,rect.top + 21), funktionspfeil_bmp, classes.rect(0,0,21,21), clwhite);
          end;
        end;
      end;
      3: if arow <> 0 then
        begin
          sggraphen.canvas.brush.color := clwindow;
          sggraphen.canvas.pen.color := clwindow;
          sggraphen.canvas.rectangle(rect);
          sggraphen.canvas.textout(rect.left + 4,rect.top + 4,sggraphen.cells[acol, arow]);
        end;
      4: if arow <> 0 then
        begin
          sggraphen.canvas.brush.color := clwindow;
          sggraphen.canvas.pen.color := clwindow;
          sggraphen.canvas.rectangle(rect);
          iltypennormal.draw(sggraphen.canvas, rect.left + 3,rect.top + 3,maximum(0,ctyp.items.indexof(sggraphen.cells[acol, arow])));
        end;
      5: if arow <> 0 then
        begin
          sggraphen.canvas.pen.color := clwhite;
					sggraphen.canvas.brush.color := clwhite;
					sggraphen.canvas.rectangle(rect.left, rect.top, rect.right, rect.bottom);
          sggraphen.canvas.pen.color := clblack;
					sggraphen.canvas.brush.color := vali(sggraphen.cells[acol, arow]);
          sggraphen.canvas.rectangle(rect.left + 5,rect.top + 5,rect.right - 5,rect.bottom - 5);
        end;
    end;
  sggraphen.canvas.pen.color := clblack;
  sggraphen.canvas.brush.color := clblack;
end;

procedure Tgrapheneigenschaftenform.ctypChange(Sender: TObject);
var 
  zaehler: Integer;
begin
  sggraphen.cells[4,sggraphen.selection.top] := ctyp.Text;
end;

procedure Tgrapheneigenschaftenform.ctypDrawItem(Control: TWinControl;
  Index: Integer; Rect: TRect; State: TOwnerDrawState);
begin
  with ctyp.canvas do
  begin
    pen.style := pssolid;
    if odselected in state then
    begin
      pen.color := clhighlight;
      brush.color := clhighlight;
			rectangle(rect);
			iltypenauswahl.draw(ctyp.canvas, rect.left, rect.top, index);
    end
		else
    begin
      pen.color := clwindow;
      brush.color := clwindow;
      rectangle(rect);
      iltypennormal.draw(ctyp.canvas, rect.left, rect.top, index);
    end;
    pen.color := clblack;
    brush.color := clblack;
  end;
end;

procedure Tgrapheneigenschaftenform.causwahlClick(Sender: TObject);
var 
  zaehler: Integer;
begin
  sggraphen.cells[0,sggraphen.selection.top] := stri(Integer(causwahl.Checked));
end;

procedure Tgrapheneigenschaftenform.FormCreate(Sender: TObject);
var 
  tempgridrect: tgridrect;
  zaehler, x, y: Longint;
  tempbitmap: tbitmap;
begin
	Constraints.MaxHeight := 0;
	with sggraphen do
	begin
		cells[1,0] := {$ifdef usa}'x axis' {$else}'x-Achse'{$endif};
		cells[3,0] := {$ifdef usa}'y axis' {$else}'y-Achse'{$endif};
    cells[4,0] := {$ifdef usa}'Type' {$else}'Typ'{$endif};
    cells[5,0] := {$ifdef usa}'Color' {$else}'Farbe'{$endif};
    colwidths[0] := 21;
    colwidths[2] := 21;
    colwidths[4] := 62;
    colwidths[5] := 62;
    tempgridrect.left := 0;
    tempgridrect.top := -1;
    tempgridrect.right := 5;
    tempgridrect.bottom := -1;
    setvisible(False);
    Enabled := False;
    selection := tempgridrect;
  end;
  for zaehler := 0 to iltypennormal.Count - 1 do
  begin
    tempbitmap := tbitmap.Create;
    iltypennormal.getbitmap(zaehler, tempbitmap);
    for x := 0 to tempbitmap.Width - 1 do for y := 0 to tempbitmap.Height - 1 do tempbitmap.canvas.pixels[x, y] := $ffffff - tempbitmap.canvas.pixels[x, y];
    iltypenauswahl.AddMasked(tempbitmap, clblack);
    tempbitmap.Free;
  end;
  funktionspfeil_bmp_invers := tbitmap.Create;
	funktionspfeil_bmp_invers.Width := funktionspfeil_bmp.Width;
	funktionspfeil_bmp_invers.Height := funktionspfeil_bmp.Height;
	for x := 0 to funktionspfeil_bmp.Width - 1 do for y := 0 to funktionspfeil_bmp.Height - 1 do funktionspfeil_bmp_invers.canvas.pixels[x, y] := $ffffff - funktionspfeil_bmp.canvas.pixels[x, y];
end;

procedure Tgrapheneigenschaftenform.bneuClick(Sender: TObject);
var
	tempgridrect: tgridrect;
	canselect: Boolean;
begin
	bneu.Enabled := sggraphen.rowcount < pakgraf.max;
	bloeschen.Enabled := True;
	ballesloeschen.Enabled := True;
	sggraphen.Enabled := True;
	tempgridrect.left := 0;
	tempgridrect.top := sggraphen.rowcount - 1;
	tempgridrect.right := 5;
	tempgridrect.bottom := sggraphen.rowcount - 1;
	sggraphen.selection := tempgridrect;
	if sgGraphen.Scrollbars <> ssNone then sggraphen.rowcount := sggraphen.rowcount + 1;
	sggraphen.FixedRows := 1;
	sgGraphen.ScrollBars := ssVertical;
	Constraints.MaxHeight := Constraints.MaxHeight + sgGraphen.DefaultRowHeight + 1;
	Height := Height + sgGraphen.DefaultRowHeight + 1;
	Constraints.MinHeight := Maximum(Constraints.MinHeight, 227 + Height - ClientHeight - 27 + sgGraphen.DefaultRowHeight + 1);
	sggraphen.toprow := sggraphen.rowcount - sggraphen.visiblerowcount;
	tempgridrect.left := 0;
	tempgridrect.top := sggraphen.rowcount - 1;
	tempgridrect.right := 5;
	tempgridrect.bottom := sggraphen.rowcount - 1;
	sggraphen.selection := tempgridrect;
	sggraphen.cells[0,sggraphen.rowcount - 1] := '1';
	sggraphen.cells[1,sggraphen.rowcount - 1] := crechtswert.items[0];
	sggraphen.cells[3,sggraphen.rowcount - 1] := chochwert.items[0];
	sggraphen.cells[4,sggraphen.rowcount - 1] := ctyp.items[6];
	sggraphen.cells[5,sggraphen.rowcount - 1] := stri(clblack);
	sggraphenSelectCell(self, 0,sggraphen.rowcount - 1,canselect);
	formresize(self);
end;

procedure Tgrapheneigenschaftenform.bloeschenClick(Sender: TObject);
var
	tempgridrect: tgridrect;
	canselect: Boolean;
	zaehler: Integer;
begin
  bneu.Enabled := True;
  bloeschen.Enabled := sggraphen.rowcount > 2;
  ballesloeschen.Enabled := sggraphen.rowcount > 2;
  for zaehler := sggraphen.selection.top to sggraphen.rowcount - 2 do sggraphen.rows[zaehler] := sggraphen.rows[zaehler + 1];
  if sggraphen.rowcount > 2 then
  begin
    sggraphen.FixedRows := 1;
    //  	sggraphen.toprow:=1;
    sggraphenSelectCell(self, 0,sggraphen.selection.top, canselect);
  end
  else
	begin
    tempgridrect.left := 0;
		tempgridrect.top := -1;
    tempgridrect.right := 5;
    tempgridrect.bottom := -1;
    sggraphen.selection := tempgridrect;
    setvisible(False);
    sggraphen.Enabled := False;
  end;
  sggraphen.rowcount := sggraphen.rowcount - 1;
  formresize(self);
end;

procedure Tgrapheneigenschaftenform.ballesloeschenClick(Sender: TObject);
var 
  tempgridrect: tgridrect;
begin
  bneu.Enabled := True;
  if messagedlg('Sollen wirklich alle Daten gelöscht werden?', mtConfirmation, [mbYes, mbNo], 0) = mrYes then
  begin
    bloeschen.Enabled := False;
    ballesloeschen.Enabled := False;
    tempgridrect.left := 0;
    tempgridrect.top := -1;
    tempgridrect.right := 5;
    tempgridrect.bottom := -1;
    sggraphen.selection := tempgridrect;
    setvisible(False);
		sggraphen.Enabled := False;
    sggraphen.rowcount := 1;
    formresize(self);
  end;
end;

procedure Tgrapheneigenschaftenform.crechtswertChange(Sender: TObject);
var 
  zaehler: Integer;
begin
  sggraphen.cells[1,sggraphen.selection.top] := crechtswert.Text;
end;

procedure Tgrapheneigenschaftenform.chochwertChange(Sender: TObject);
var
	zaehler: Integer;
begin
	sggraphen.cells[3,sggraphen.selection.top] := chochwert.Text;
end;

procedure Tgrapheneigenschaftenform.sggraphenMouseDown(Sender: TObject;
	Button: TMouseButton; Shift: TShiftState; X, Y: Integer);
var
	col, row, zaehler: Integer;
	alle: Boolean;
begin
	sggraphen.MouseToCell(x, y, col, row);
	if (col = 0) and (row = 0) then
	begin
		alle := True;
		for zaehler := 1 to sggraphen.rowcount - 1 do if sggraphen.cells[0,zaehler] <> '1' then alle := False;
		for zaehler := 1 to sggraphen.rowcount - 1 do sggraphen.cells[0,zaehler] := stri(Integer(not alle));
		causwahl.Checked := not alle;
		sggraphen.invalidate;
	end;
end;

procedure Tgrapheneigenschaftenform.FormDestroy(Sender: TObject);
begin
	funktionspfeil_bmp_invers.Free;
end;

procedure Tgrapheneigenschaftenform.bokClick(Sender: TObject);
var
	dest: textfile;
	line: String;
	c, Zaehler, Zaehler2: Integer;
	Daten: TBereichsgrenzenDaten;
	sgGrenzen: TStringGrid;
begin
	datei_loeschen(graphdat_file);
  assignfile(dest, graphdat_file);
  rewrite(dest);
  for c := 1 to sggraphen.RowCount - 1 do
  begin
		if sggraphen.cells[1,c] = '[ konstant ]' then line := ''
		else line := sggraphen.cells[1,c];
    while length(line) < entry do line := line + ' ';
    if sggraphen.cells[3,c] = '[ konstant ]' then line := line + ''
    else line := line + sggraphen.cells[3,c];
    while length(line) < 2 * entry do line := line + ' ';
    if trim(line) <> '' then
    begin
			line := line + sggraphen.cells[4,c];
      while length(line) < 3 * entry do line := line + ' ';
      if getfarbnr(vali(sggraphen.cells[5,c])) = 8 then line := line + cfarbe.items[0]
			else line := line + cfarbe.items[getfarbnr(vali(sggraphen.cells[5,c]))];
      while length(line) < 4 * entry do line := line + ' ';
			line := line + '';//afarbe
      while length(line) < 5 * entry do line := line + ' ';
      line := line + sggraphen.cells[5,c];
      while length(line) < 6 * entry do line := line + ' ';
			writeln(dest, line);
		end
		else writeln(dest, '');
  end;
  closefile(dest);
  with pgrafenfenster(parent_graph)^ do
  begin
		for c := 1 to pakgraf.max do eigen.graphauswahl[c] := False;
    for c := 1 to sggraphen.rowcount - 1 do if not ((sggraphen.cells[1,c] = '[ konstant ]')) then eigen.graphauswahl[c] := Boolean(vali(sggraphen.cells[0,c]));
		Name := ename.Text;

    sgGrenzen := TStringGrid.Create(Self);
	  read_datfile(nil, Daten, sgGrenzen);
		if cRechtswertAchse.Checked then
    begin
      for Zaehler := 1 to pakgraf.Max do if Graf_Data[Zaehler].Status then
      begin
      	for Zaehler2 := 1 to sgGrenzen.RowCount - 1 do if Gross(Trim(sgGrenzen.Cells[0, Zaehler2])) = Gross(Trim(Graf_Data[Zaehler].xBez)) then
				begin
					Daten.AutoSkalierung[Zaehler2] := (Daten.AutoSkalierung[Zaehler2] div 2) * 2 + 1;
					AutoSkaliere(Zaehler2, Daten, sgGrenzen);
        end;
      end;
    end;
    if cHochwertAchse.Checked then
    begin
      for Zaehler := 1 to pakgraf.Max do if Graf_Data[Zaehler].Status then
			begin
      	for Zaehler2 := 1 to sgGrenzen.RowCount - 1 do if Gross(Trim(sgGrenzen.Cells[0, Zaehler2])) = Gross(Trim(Graf_Data[Zaehler].yBez)) then
				begin
					Daten.AutoSkalierung[Zaehler2] := (Daten.AutoSkalierung[Zaehler2] div 2) * 2 + 1;
					AutoSkaliere(Zaehler2, Daten, sgGrenzen);
        end;
    	end;
		end;
		SetzeBereichsgrenzen(nil, Daten, sgGrenzen);

		endpos.x := startpos.x + ebreite.Value - 1;
		endpos.y := startpos.y + ehoehe.Value - 1;
	end;

	with PGrafenfenster(parent_graph)^ do
	begin
(*	 endpos.x:=startpos.x+dlg_grafendarstellung.ebreite.value-1;
	 endpos.y:=startpos.y+dlg_grafendarstellung.ehoehe.value-1;
	 name:=dlg_grafendarstellung.ename.text;*)
		for c := 1 to pakgraf.max do Graf_data[c].status := eigen.GraphAuswahl[c];
		for c := 1 to pakgraf.max do Temp_status[c] := eigen.GraphAuswahl[c];
		{%B7}

(*	 eigen.show_f:=dlg_grafendarstellung.cid_gd_show_f.checked;
	 eigen.show_diff1:=dlg_grafendarstellung.cid_gd_show_diff1.checked;
	 eigen.show_diff2:=dlg_grafendarstellung.cid_gd_show_diff2.checked;
	 eigen.show_integral:=dlg_grafendarstellung.cid_gd_show_integral.checked;
	 eigen.show_average:=dlg_grafendarstellung.cid_gd_show_average.checked;
	 eigen.scale_x:=dlg_grafendarstellung.cid_gd_scale_x.checked;
	 eigen.scale_y:=dlg_grafendarstellung.cid_gd_scale_y.checked;
	 draw[0]:=dlg_grafendarstellung.cid_draw_current.checked;
	 draw[1]:=dlg_grafendarstellung.cid_draw_1.checked;
	 draw[2]:=dlg_grafendarstellung.cid_draw_2.checked;
	 draw[3]:=dlg_grafendarstellung.cid_draw_3.checked;
	 draw[4]:=dlg_grafendarstellung.cid_draw_4.checked;

	 darstellung[1] := eigen.show_f;
	 darstellung[2] := eigen.show_diff1;
	 darstellung[3] := eigen.show_diff2;
	 darstellung[4] := eigen.show_integral;*)
		{eigen.show_average} {Mittelwert noch nicht programmiert !}

		if (eigen.scale_x) and (eigen.scale_y) then scale_both;
		if (eigen.scale_x) and not ((eigen.scale_y)) then scale_x;
		if not (eigen.scale_x) and (eigen.scale_y) then scale_y;

		GetVarData;
		for c := 1 to pakgraf.max do graf_data[c].status := temp_status[c];

		grafen_einrichten;
		verschiebe_rel_nullpunkt;
	end;
	close;
end;

procedure Tgrapheneigenschaftenform.crechtswertachseClick(Sender: TObject);
var OldChecked: Boolean;
begin
	if not nicht_update then
	begin
		OldChecked := crechtswertachse.Checked;
		crechtswertachse.Checked := True;
		if not OldChecked then MessageDlg('Die Autoskalierung kann hier nicht ausgeschaltet werden. Bitte öffnen Sie dazu die Bereichsgrenzen und schalten die Autoskalierung bei den gewünschten Variablen manuell aus.', mtInformation, [mbOk], 0);
	end;
end;

procedure Tgrapheneigenschaftenform.chochwertachseClick(Sender: TObject);
var OldChecked: Boolean;
begin
	if not nicht_update then
	begin
		OldChecked := chochwertachse.Checked;
		chochwertachse.Checked := True;
		if not OldChecked then MessageDlg('Die Autoskalierung kann hier nicht ausgeschaltet werden. Bitte öffnen Sie dazu die Bereichsgrenzen und schalten die Autoskalierung bei den gewünschten Variablen manuell aus.', mtInformation, [mbOk], 0);
	end;
end;

procedure Tgrapheneigenschaftenform.babbruchClick(Sender: TObject);
begin
	close;
end;

procedure Tgrapheneigenschaftenform.FormClose(Sender: TObject;
	var Action: TCloseAction);
var Fenster: TGEdit;
		c: Integer;
		Benutzt: Boolean;
begin
	with PGrafenfenster(parent_graph)^ do
	begin
		Fenster := TGEdit(FParent);
		Benutzt := False;
		for c := 1 to pakgraf.max do if eigen.Graphauswahl[c] then Benutzt := True;
		if not Benutzt then
		begin
			if MessageDlg('Für das Graphenfenster "' + PGrafenfenster(parent_graph).Name + '" wurden keine keine Zuweisungen ausgewählt. Soll es gelöscht werden?', mtConfirmation, [mbYes, mbNo], 0) = mrYes then
			begin
				if Fenster.neu = parent_graph then Fenster.neu := nil;
				Fenster.Liste.Free(parent_graph);
			end;
		end;
		Fenster.neu_zeichnen;
	end;
	pakmaform.enabled := True;
	ebenenform.enabled := True;
	animationselementeuebersichtform.enabled := True;
	neueelementeform.enabled := True;
	if pakmaform.bereichsgrenzen <> NIL then
	begin
		pakmaform.bereichsgrenzen.bOKClick(Self);
		repeat
			application.ProcessMessages;
		until pakmaform.bereichsgrenzen = NIL;
	end;
end;

procedure Tgrapheneigenschaftenform.bBereichsgrenzenClick(Sender: TObject);
begin
	if pakmaform.bereichsgrenzen <> NIL then
	begin
		pakmaform.bereichsgrenzen.left := left - (pakmaform.bereichsgrenzen.width - width) div 2;
		pakmaform.bereichsgrenzen.top := top + height;
		pakmaform.bereichsgrenzen.Show;
	end
	else
	begin
		pakmaform.bereichsgrenzen := tbereichsgrenzen.Create(application);
		pakmaform.bereichsgrenzen.left := left - (pakmaform.bereichsgrenzen.width - width) div 2;
		pakmaform.bereichsgrenzen.top := top + height;
	end;
	pakmaform.bereichsgrenzen.FormStyle := fsNormal;
end;

end.