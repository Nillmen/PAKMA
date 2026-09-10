object eigenschaftenform: Teigenschaftenform
  Left = 324
  Top = 248
  BorderIcons = [biSystemMenu]
  BorderStyle = bsDialog
  Caption = 'Attributes'
  ClientHeight = 309
  ClientWidth = 957
  Color = clBtnFace
  Font.Charset = DEFAULT_CHARSET
  Font.Color = clWindowText
  Font.Height = -11
  Font.Name = 'MS Sans Serif'
  Font.Style = []
  OldCreateOrder = False
  OnActivate = FormActivate
  OnCreate = FormCreate
  OnDestroy = FormDestroy
  OnHide = FormHide
  OnResize = FormResize
  OnShow = FormShow
  PixelsPerInch = 96
  TextHeight = 13
  object lname: TLabel
    Left = 8
    Top = 11
    Width = 31
    Height = 13
    Caption = '&Name:'
    FocusControl = ename
  end
  object ename: TEdit
    Left = 42
    Top = 8
    Width = 220
    Height = 21
    TabOrder = 0
    OnChange = enameChange
  end
  object pceigenschaften: TPageControl
    Left = 8
    Top = 40
    Width = 937
    Height = 233
    ActivePage = tsdarstellung
    TabOrder = 1
    OnChange = pceigenschaftenChange
    object tsdarstellung: TTabSheet
      Caption = 'Display'
      OnShow = tsdarstellungShow
      object blinienfarbe: TSpeedButton
        Left = 71
        Top = 8
        Width = 44
        Height = 22
        GroupIndex = 1
        Down = True
        Flat = True
        OnClick = blinienfarbeClick
      end
      object llinienfarbe: TLabel
        Left = 8
        Top = 13
        Width = 49
        Height = 13
        Caption = '&Line color:'
        OnClick = blinienfarbeClick
      end
      object lliniendicke: TLabel
        Left = 8
        Top = 54
        Width = 51
        Height = 13
        Caption = 'Line &width:'
        OnClick = bliniendickeClick
      end
      object llinienart: TLabel
        Left = 8
        Top = 94
        Width = 47
        Height = 13
        Caption = 'Line style:'
        OnClick = blinienartClick
      end
      object lfuellfarbe: TLabel
        Left = 25
        Top = 135
        Width = 41
        Height = 13
        Caption = '&Fill color:'
        OnClick = bfuellfarbeClick
      end
      object bliniendicke: TSpeedButton
        Left = 71
        Top = 49
        Width = 44
        Height = 22
        GroupIndex = 1
        Flat = True
        OnClick = bliniendickeClick
      end
      object blinienart: TSpeedButton
        Left = 71
        Top = 89
        Width = 44
        Height = 22
        GroupIndex = 1
        Flat = True
        OnClick = blinienartClick
      end
      object bfuellfarbe: TSpeedButton
        Left = 71
        Top = 130
        Width = 44
        Height = 22
        GroupIndex = 1
        Flat = True
        OnClick = bfuellfarbeClick
      end
      object Bevel1: TBevel
        Left = 122
        Top = 0
        Width = 2
        Height = 159
        Shape = bsLeftLine
      end
      object lrveinzelvektor: TLabel
        Left = 8
        Top = -2
        Width = 65
        Height = 13
        Caption = 'Single vector:'
        Visible = False
      end
      object xliniendicke: TGroupBox
        Left = 130
        Top = 8
        Width = 112
        Height = 144
        Caption = ' Line width '
        TabOrder = 1
        Visible = False
        object bkeine: TSpeedButton
          Left = 8
          Top = 16
          Width = 96
          Height = 24
          GroupIndex = 3
          Down = True
          Caption = 'no line'
          Flat = True
          OnClick = bkeineClick
        end
        object bduenn: TSpeedButton
          Left = 8
          Top = 40
          Width = 96
          Height = 24
          GroupIndex = 3
          Flat = True
          OnClick = bduennClick
        end
        object bmittel: TSpeedButton
          Left = 8
          Top = 64
          Width = 96
          Height = 24
          GroupIndex = 3
          Flat = True
          OnClick = bmittelClick
        end
        object bdick: TSpeedButton
          Left = 8
          Top = 88
          Width = 96
          Height = 24
          GroupIndex = 3
          Flat = True
          OnClick = bmittelClick
        end
        object bsehrdick: TSpeedButton
          Left = 8
          Top = 112
          Width = 96
          Height = 24
          GroupIndex = 3
          Flat = True
          OnClick = bmittelClick
        end
      end
      object xlinienart: TGroupBox
        Left = 130
        Top = 8
        Width = 112
        Height = 144
        Caption = ' Line style '
        TabOrder = 2
        Visible = False
        object bsolid: TSpeedButton
          Left = 8
          Top = 16
          Width = 96
          Height = 24
          GroupIndex = 2
          Down = True
          Flat = True
          OnClick = bsolidClick
        end
        object bdash: TSpeedButton
          Left = 8
          Top = 40
          Width = 96
          Height = 24
          GroupIndex = 2
          Flat = True
          OnClick = bdashClick
        end
        object bdot: TSpeedButton
          Left = 8
          Top = 64
          Width = 96
          Height = 24
          GroupIndex = 2
          Flat = True
          OnClick = bdashClick
        end
        object bdashdot: TSpeedButton
          Left = 8
          Top = 88
          Width = 96
          Height = 24
          GroupIndex = 2
          Flat = True
          OnClick = bdashClick
        end
        object bdashdotdot: TSpeedButton
          Left = 8
          Top = 112
          Width = 96
          Height = 24
          GroupIndex = 2
          Flat = True
          OnClick = bdashClick
        end
      end
      object xfarbe: TGroupBox
        Left = 130
        Top = 8
        Width = 112
        Height = 144
        Caption = ' Line color'
        TabOrder = 0
        object banderefarbe: TSpeedButton
          Left = 8
          Top = 112
          Width = 96
          Height = 24
          Caption = 'Other color'
          Flat = True
          OnClick = banderefarbeClick
        end
        object cgfarbe: TColorGrid
          Left = 8
          Top = 16
          Width = 96
          Height = 96
          ClickEnablesColor = True
          BackgroundEnabled = False
          TabOrder = 0
          OnChange = cgfarbeChange
        end
      end
      object cfuellfarbe: TCheckBox
        Left = 8
        Top = 133
        Width = 16
        Height = 17
        Checked = True
        State = cbChecked
        TabOrder = 3
        OnClick = cfuellfarbeClick
      end
    end
    object tsp1: TTabSheet
      Caption = 'P1'
      ImageIndex = 1
      OnShow = tsp1Show
      inline frP1: TfrPunktverbindung
        inherited brelativ: TSpeedButton
          Visible = False
          OnClick = frP1brelativClick
        end
        inherited babsolut: TSpeedButton
          OnClick = frP1babsolutClick
        end
        inherited bfixiert: TSpeedButton
          OnClick = frP1bfixiertClick
        end
        inherited bkonstanteform: TSpeedButton
          OnClick = frP1bkonstanteformClick
        end
        inherited bnachlaeufer: TSpeedButton
          OnClick = frP1bnachlaeuferClick
        end
        inherited bRelativZu: TSpeedButton
          Caption = 'Rel. to P2'
          OnClick = frP1bRelativZuClick
        end
        inherited xrelativ: TGroupBox
          inherited cRelativDx: TComboBox
            OnChange = frP1cdxChange
          end
          inherited eRelativFaktorDx: TEdit
            OnChange = frP1cdxChange
            OnKeyPress = frP1eFaktorDxKeyPress
          end
          inherited cRelativDy: TComboBox
            OnChange = frP1cdxChange
          end
          inherited eRelativFaktorDy: TEdit
            OnChange = frP1cdxChange
            OnKeyPress = frP1eFaktorDyKeyPress
          end
        end
        inherited xFixiert: TGroupBox
          inherited cFixiertBildhintergrund: TCheckBox
            OnClick = frP1cFixiertBildhintergrundClick
          end
        end
        inherited xnachlaeufer: TGroupBox
          inherited bNachlaeuferElementnamenZeigen: TSpeedButton
            OnClick = frP1bNachlaeuferElementnamenZeigenClick
          end
          inherited bNachlaeuferWaehlen: TSpeedButton
            OnClick = frP1bNachlaeuferWaehlenClick
          end
          inherited cNachlaeuferElement: TComboBox
            OnChange = frP1cNachlaeuferElementChange
          end
          inherited cNachlaeuferPunkt: TComboBox
            OnChange = frP1cNachlaeuferPunktChange
          end
        end
        inherited xabsolut: TGroupBox
          inherited bAbsolutAbsNullpunktSetzen: TSpeedButton
            GroupIndex = 21
            OnClick = frP1bAbsolutAbsNullpunktSetzenClick
          end
          inherited bAbsolutElementnamenZeigen: TSpeedButton
            GroupIndex = 20
            OnClick = frP1bAbsolutElementnamenZeigenClick
          end
          inherited bAbsolutNullpunktLoeschen: TSpeedButton
            OnClick = frP1bAbsolutNullpunktLoeschenClick
          end
          inherited bAbsolutRelNullpunkt: TSpeedButton
            GroupIndex = 22
            OnClick = frP1bAbsolutRelNullpunktClick
          end
          inherited bAbsolutWaehlen: TSpeedButton
            OnClick = frP1bAbsolutWaehlenClick
          end
          inherited rKartesisch: TRadioButton
            OnClick = frP1rKartesischClick
          end
          inherited cAbsolutX: TComboBox
            OnChange = frP1cAbsolutXEditChange
          end
          inherited eAbsolutFaktorX: TEdit
            OnChange = frP1cAbsolutXChange
          end
          inherited cAbsolutY: TComboBox
            OnChange = frP1cAbsolutYEditChange
          end
          inherited eAbsolutFaktorY: TEdit
            OnChange = frP1cAbsolutXChange
          end
          inherited pX: TPanel
            Enabled = True
            inherited rAbsolutXBereich: TRadioButton
              OnClick = frP1rAbsolutXBereichClick
            end
            inherited rAbsolutXIn: TRadioButton
              OnClick = frP1rAbsolutXBereichClick
            end
            inherited cAbsolutXIn: TComboBox
              OnChange = frP1cAbsolutXInChange
            end
            inherited rAbsolutXWieY: TRadioButton
              OnClick = frP1rAbsolutXBereichClick
            end
            inherited cAbsolutXGraph: TComboBox
              OnChange = frP1cAbsolutXGraphChange
            end
          end
          inherited pY: TPanel
            Enabled = True
            inherited rAbsolutYBereich: TRadioButton
              OnClick = frP1rAbsolutYBereichClick
            end
            inherited rAbsolutYIn: TRadioButton
              OnClick = frP1rAbsolutYBereichClick
            end
            inherited cAbsolutYIn: TComboBox
              OnChange = frP1cAbsolutYInChange
            end
            inherited cAbsolutYGraph: TComboBox
              OnChange = frP1cAbsolutYGraphChange
            end
            inherited rAbsolutYWieX: TRadioButton
              OnClick = frP1rAbsolutYBereichClick
            end
          end
          inherited cAbsolutXWie: TComboBox
            OnChange = frP1cAbsolutXChange
          end
          inherited cAbsolutYWie: TComboBox
            OnChange = frP1cAbsolutXChange
          end
          inherited cAbsolutRelNullpunkt: TComboBox
            OnChange = frP1cAbsolutRelNullpunktChange
          end
          inherited cAbsolutRelNullpunktPunkt: TComboBox
            OnChange = frP1cAbsolutRelNullpunktPunktChange
          end
          inherited cAbsolutAlternativeSkalierungX: TCheckBox
            OnClick = frP1cAbsolutAlternativeSkalierungXClick
          end
          inherited cAbsolutAlternativeSkalierungY: TCheckBox
            OnClick = frP1cAbsolutAlternativeSkalierungYClick
          end
          inherited rPolar: TRadioButton
            Caption = '&Polar coordinate (r, phi)'
            OnClick = frP1rKartesischClick
          end
          inherited eAbsolutPhiNull: TSpinEdit
            OnChange = frP1cAbsolutXChange
          end
        end
      end
    end
    object tsp2: TTabSheet
      Caption = 'P2'
      ImageIndex = 2
      OnShow = tsp2Show
      inline frP2: TfrPunktverbindung
        inherited brelativ: TSpeedButton
          Visible = False
          OnClick = frP2brelativClick
        end
        inherited babsolut: TSpeedButton
          OnClick = frP2babsolutClick
        end
        inherited bfixiert: TSpeedButton
          OnClick = frP2bfixiertClick
        end
        inherited bkonstanteform: TSpeedButton
          OnClick = frP2bkonstanteformClick
        end
        inherited bnachlaeufer: TSpeedButton
          OnClick = frP2bnachlaeuferClick
        end
        inherited bRelativZu: TSpeedButton
          Caption = 'Rel. to P1'
          OnClick = frP2bRelativZuClick
        end
        inherited xrelativ: TGroupBox
          inherited cRelativDx: TComboBox
            OnChange = frP2cdxChange
          end
          inherited eRelativFaktorDx: TEdit
            OnChange = frP2cdxChange
            OnKeyPress = frP2eFaktorDxKeyPress
          end
          inherited cRelativDy: TComboBox
            OnChange = frP2cdxChange
          end
          inherited eRelativFaktorDy: TEdit
            OnChange = frP2cdxChange
            OnKeyPress = frP2eFaktorDyKeyPress
          end
        end
        inherited xFixiert: TGroupBox
          inherited cFixiertBildhintergrund: TCheckBox
            OnClick = frP2cFixiertBildhintergrundClick
          end
        end
        inherited xnachlaeufer: TGroupBox
          inherited bNachlaeuferElementnamenZeigen: TSpeedButton
            OnClick = frP1bNachlaeuferElementnamenZeigenClick
          end
          inherited bNachlaeuferWaehlen: TSpeedButton
            OnClick = frP2bNachlaeuferWaehlenClick
          end
          inherited cNachlaeuferElement: TComboBox
            OnChange = frP2cNachlaeuferElementChange
          end
          inherited cNachlaeuferPunkt: TComboBox
            OnChange = frP2cNachlaeuferPunktChange
          end
        end
        inherited xabsolut: TGroupBox
          inherited bAbsolutAbsNullpunktSetzen: TSpeedButton
            OnClick = frP2bAbsolutAbsNullpunktSetzenClick
          end
          inherited bAbsolutElementnamenZeigen: TSpeedButton
            OnClick = frP2bAbsolutElementnamenZeigenClick
          end
          inherited bAbsolutNullpunktLoeschen: TSpeedButton
            OnClick = frP2bAbsolutNullpunktLoeschenClick
          end
          inherited bAbsolutRelNullpunkt: TSpeedButton
            OnClick = frP2bAbsolutRelNullpunktClick
          end
          inherited bAbsolutWaehlen: TSpeedButton
            OnClick = frP2bAbsolutWaehlenClick
          end
          inherited rKartesisch: TRadioButton
            OnClick = frP2rKartesischClick
          end
          inherited cAbsolutX: TComboBox
            OnChange = frP2cAbsolutXEditChange
          end
          inherited eAbsolutFaktorX: TEdit
            OnChange = frP2cAbsolutXChange
          end
          inherited cAbsolutY: TComboBox
            OnChange = frP2cAbsolutYEditChange
          end
          inherited eAbsolutFaktorY: TEdit
            OnChange = frP2cAbsolutXChange
          end
          inherited pX: TPanel
            Enabled = True
            inherited rAbsolutXBereich: TRadioButton
              OnClick = frP2rAbsolutXBereichClick
            end
            inherited rAbsolutXIn: TRadioButton
              OnClick = frP2rAbsolutXBereichClick
            end
            inherited cAbsolutXIn: TComboBox
              OnChange = frP2cAbsolutXInChange
            end
            inherited rAbsolutXWieY: TRadioButton
              OnClick = frP2rAbsolutXBereichClick
            end
            inherited cAbsolutXGraph: TComboBox
              OnChange = frP2cAbsolutXGraphChange
            end
          end
          inherited pY: TPanel
            Enabled = True
            inherited rAbsolutYBereich: TRadioButton
              OnClick = frP2rAbsolutYBereichClick
            end
            inherited rAbsolutYIn: TRadioButton
              OnClick = frP2rAbsolutYBereichClick
            end
            inherited cAbsolutYIn: TComboBox
              OnChange = frP2cAbsolutYInChange
            end
            inherited cAbsolutYGraph: TComboBox
              OnChange = frP2cAbsolutYGraphChange
            end
            inherited rAbsolutYWieX: TRadioButton
              OnClick = frP2rAbsolutYBereichClick
            end
          end
          inherited cAbsolutXWie: TComboBox
            OnChange = frP2cAbsolutXChange
          end
          inherited cAbsolutYWie: TComboBox
            OnChange = frP2cAbsolutXChange
          end
          inherited cAbsolutRelNullpunkt: TComboBox
            OnChange = frP2cAbsolutRelNullpunktChange
          end
          inherited cAbsolutRelNullpunktPunkt: TComboBox
            OnChange = frP2cAbsolutRelNullpunktPunktChange
          end
          inherited cAbsolutAlternativeSkalierungX: TCheckBox
            OnClick = frP2cAbsolutAlternativeSkalierungXClick
          end
          inherited cAbsolutAlternativeSkalierungY: TCheckBox
            OnClick = frP2cAbsolutAlternativeSkalierungYClick
          end
          inherited rPolar: TRadioButton
            Caption = '&Polar coordinate (r, phi)'
            OnClick = frP2rKartesischClick
          end
          inherited eAbsolutPhiNull: TSpinEdit
            OnChange = frP2cAbsolutXChange
          end
        end
      end
    end
    object tsdreieck: TTabSheet
      Caption = 'Triangle'
      ImageIndex = 3
      OnShow = tsdreieckShow
      object bDreieckLinks: TSpeedButton
        Left = 8
        Top = 32
        Width = 88
        Height = 22
        GroupIndex = 4
        Down = True
        Caption = '&Left'
        Flat = True
        Margin = 3
        OnClick = bDreieckWinkelClick
      end
      object bDreieckRechts: TSpeedButton
        Left = 8
        Top = 54
        Width = 88
        Height = 22
        GroupIndex = 4
        Caption = '&Right'
        Flat = True
        Margin = 3
        OnClick = bDreieckWinkelClick
      end
      object Label2: TLabel
        Left = 8
        Top = 8
        Width = 34
        Height = 13
        Caption = 'Display'
      end
    end
    object tsBenutzerBitmap: TTabSheet
      Caption = 'User defined bitmap'
      ImageIndex = 4
      OnShow = tsBenutzerBitmapShow
      object bBenutzerBitmapZuweisen: TSpeedButton
        Left = 8
        Top = 8
        Width = 88
        Height = 22
        AllowAllUp = True
        Caption = '&Assign'
        Flat = True
        Glyph.Data = {
          36010000424D3601000000000000760000002800000011000000100000000100
          040000000000C000000000000000000000001000000000000000000000000000
          80000080000000808000800000008000800080800000C0C0C000808080000000
          FF0000FF000000FFFF00FF000000FF00FF00FFFF0000FFFFFF00555555555555
          555550000000555555555555555550000000800000000000005550000000007B
          7B7B7B7B7B05500000000F07B7B7B7B7B705500000000B0B7B7B7B7B7B705000
          00000FB0B7B7B7B7B7B0500000000BF07B7B7B7B7B7B000000000FBF000007B7
          B7B7000000000BFBFBFBF0000000500000000FBFBFBFBFBFB055500000000BFB
          FBFBFBFBF055500000000FBFBF00000005555000000050000055555555555000
          0000555555555555555550000000555555555555555550000000}
        Margin = 3
        OnClick = bBenutzerBitmapZuweisenClick
      end
      object bBenutzerBitmapExportieren: TSpeedButton
        Left = 8
        Top = 30
        Width = 88
        Height = 22
        AllowAllUp = True
        Caption = '&Export'
        Flat = True
        Glyph.Data = {
          F6000000424DF600000000000000760000002800000010000000100000000100
          0400000000008000000000000000000000001000000000000000000000000000
          80000080000000808000800000008000800080800000C0C0C000808080000000
          FF0000FF000000FFFF00FF000000FF00FF00FFFF0000FFFFFF00555555555555
          5555580000000000008550CC08CCF770CC0550CC08CCF770CC0550CC07887770
          CC0550CC60000006CC0550CCCCCCCCCCCC0550C6000000006C0550C0FFFFFFFF
          0C0550C0FFFFFFFF0C0550C0FFFFFFFF0C0550C0FFFFFFFF0C055000FFFFFFFF
          000550C0FFFFFFFF0C0558000000000000855555555555555555}
        Margin = 3
        OnClick = bBenutzerBitmapExportierenClick
      end
      object bBenutzerBitmapHorizontalGespiegelt: TSpeedButton
        Left = 110
        Top = 8
        Width = 129
        Height = 22
        AllowAllUp = True
        GroupIndex = 5
        Caption = '&Flip horizontal'
        Flat = True
        Glyph.Data = {
          EE000000424DEE000000000000007600000028000000100000000F0000000100
          0400000000007800000000000000000000001000000010000000000000000000
          80000080000000808000800000008000800080800000C0C0C000808080000000
          FF0000FF000000FFFF00FF000000FF00FF00FFFF0000FFFFFF00333333333333
          3333333333333333333333333333333333333333330330333333333330033003
          3333333009033090033330099900009990030999990990999990300999000099
          9003333009033090033333333003300333333333330330333333333333333333
          333333333333333333333333333333333333}
        Margin = 3
        OnClick = bBenutzerBitmapHorizontalGespiegeltClick
      end
      object bBenutzerBitmapVertikalGespiegelt: TSpeedButton
        Left = 110
        Top = 30
        Width = 129
        Height = 22
        AllowAllUp = True
        GroupIndex = 6
        Caption = '&Flip vertical'
        Flat = True
        Glyph.Data = {
          F6000000424DF60000000000000076000000280000000F000000100000000100
          0400000000008000000000000000000000001000000000000000000000000000
          80000080000000808000800000008000800080800000C0C0C000808080000000
          FF0000FF000000FFFF00FF000000FF00FF00FFFF0000FFFFFF00333333303333
          3330333333090333333033333309033333303333309990333330333330999033
          3330333309999903333033300000000033303333330903333330333333090333
          3330333000000000333033330999990333303333309990333330333330999033
          3330333333090333333033333309033333303333333033333330}
        Margin = 3
        Spacing = 5
        OnClick = bBenutzerBitmapHorizontalGespiegeltClick
      end
    end
    object tsFeder: TTabSheet
      Caption = 'Spring'
      ImageIndex = 5
      OnShow = tsFederShow
      object Label3: TLabel
        Left = 8
        Top = 11
        Width = 31
        Height = 13
        Caption = '&Width:'
        FocusControl = eFederBreite
      end
      object Label4: TLabel
        Left = 8
        Top = 45
        Width = 76
        Height = 13
        Caption = 'Number of &lines:'
        FocusControl = eFederAnzahlStriche
      end
      object eFederBreite: TSpinEdit
        Left = 91
        Top = 8
        Width = 41
        Height = 25
        AutoSize = False
        MaxLength = 3
        MaxValue = 999
        MinValue = 1
        TabOrder = 0
        Value = 1
        OnChange = eFederBreiteChange
      end
      object eFederAnzahlStriche: TSpinEdit
        Left = 91
        Top = 42
        Width = 41
        Height = 25
        AutoSize = False
        MaxLength = 3
        MaxValue = 999
        MinValue = 1
        TabOrder = 1
        Value = 1
        OnChange = eFederBreiteChange
      end
    end
    object tsUhr: TTabSheet
      Caption = 'P2/Clock'
      ImageIndex = 6
      OnShow = tsUhrShow
      object Label5: TLabel
        Left = 8
        Top = 11
        Width = 47
        Height = 13
        Caption = '&Linked to:'
      end
      object Label6: TLabel
        Left = 8
        Top = 40
        Width = 81
        Height = 13
        Caption = '&Full circle equals:'
      end
      object cUhrGekoppeltAn: TComboBox
        Left = 102
        Top = 8
        Width = 89
        Height = 21
        ItemHeight = 0
        MaxLength = 20
        TabOrder = 0
        OnChange = cUhrGekoppeltAnChange
      end
      object eUhrVollkreis: TEdit
        Left = 102
        Top = 37
        Width = 89
        Height = 21
        TabOrder = 1
        Text = '60.000'
        OnChange = cUhrGekoppeltAnChange
        OnKeyPress = eBreitpfeilFaktorXKeyPress
      end
    end
    object tsText: TTabSheet
      Caption = 'Text'
      ImageIndex = 7
      OnShow = tsTextShow
      object Label8: TLabel
        Left = 8
        Top = 8
        Width = 24
        Height = 13
        Caption = '&Text:'
      end
      object Label9: TLabel
        Left = 8
        Top = 40
        Width = 45
        Height = 13
        Caption = '&Font size:'
      end
      object bTextFett: TSpeedButton
        Left = 123
        Top = 37
        Width = 50
        Height = 25
        AllowAllUp = True
        GroupIndex = 7
        Caption = '&Bold'
        Flat = True
        Font.Charset = DEFAULT_CHARSET
        Font.Color = clWindowText
        Font.Height = -11
        Font.Name = 'MS Sans Serif'
        Font.Style = [fsBold]
        ParentFont = False
        OnClick = eTextTextChange
      end
      object eTextText: TEdit
        Left = 36
        Top = 5
        Width = 205
        Height = 21
        TabOrder = 0
        OnChange = eTextTextChange
      end
      object eTextSchriftgroesse: TSpinEdit
        Left = 72
        Top = 37
        Width = 41
        Height = 25
        AutoSize = False
        Font.Charset = DEFAULT_CHARSET
        Font.Color = clWindowText
        Font.Height = -11
        Font.Name = 'MS Sans Serif'
        Font.Style = []
        MaxLength = 3
        MaxValue = 999
        MinValue = 6
        ParentFont = False
        TabOrder = 1
        Value = 22
        OnChange = eTextTextChange
      end
    end
    object tsBreitpfeil: TTabSheet
      Caption = 'P2/Wide arrow'
      ImageIndex = 8
      OnShow = tsBreitpfeilShow
      object Label10: TLabel
        Left = 8
        Top = 8
        Width = 64
        Height = 13
        Caption = '&x-component:'
        FocusControl = cBreitpfeilXKomponente
      end
      object Label11: TLabel
        Left = 8
        Top = 37
        Width = 64
        Height = 13
        Caption = '&y-component:'
        FocusControl = cBreitpfeilYKomponente
      end
      object Label12: TLabel
        Left = 8
        Top = 66
        Width = 31
        Height = 13
        Caption = '&Width:'
        FocusControl = cBreitpfeilBreite
      end
      object Label13: TLabel
        Left = 8
        Top = 95
        Width = 49
        Height = 13
        Caption = '&Edit width:'
        FocusControl = eBreitpfeilEditierbreite
      end
      object Label14: TLabel
        Left = 181
        Top = 95
        Width = 36
        Height = 13
        Caption = '&Length:'
        FocusControl = eBreitpfeilLaenge
      end
      object Label15: TLabel
        Left = 8
        Top = 129
        Width = 77
        Height = 13
        Caption = '&Point of rotation:'
        FocusControl = rBreitpfeilDrehungFuss
      end
      object Label16: TLabel
        Left = 184
        Top = 8
        Width = 33
        Height = 13
        Caption = '&Factor:'
        FocusControl = eBreitpfeilFaktorX
      end
      object Label17: TLabel
        Left = 184
        Top = 37
        Width = 33
        Height = 13
        Caption = 'Fa&ctor:'
        FocusControl = eBreitpfeilFaktorY
      end
      object Label18: TLabel
        Left = 184
        Top = 66
        Width = 33
        Height = 13
        Caption = 'Factor:'
        FocusControl = eBreitpfeilFaktorBreite
      end
      object cBreitpfeilXKomponente: TComboBox
        Left = 91
        Top = 5
        Width = 89
        Height = 21
        ItemHeight = 0
        MaxLength = 20
        TabOrder = 0
        OnChange = cBreitpfeilXKomponenteChange
      end
      object cBreitpfeilBreite: TComboBox
        Left = 91
        Top = 63
        Width = 89
        Height = 21
        ItemHeight = 0
        MaxLength = 20
        TabOrder = 4
        OnChange = cBreitpfeilXKomponenteChange
      end
      object cBreitpfeilYKomponente: TComboBox
        Left = 91
        Top = 34
        Width = 89
        Height = 21
        ItemHeight = 0
        MaxLength = 20
        TabOrder = 2
        OnChange = cBreitpfeilXKomponenteChange
      end
      object pdrehpunkt: TPanel
        Left = 91
        Top = 125
        Width = 119
        Height = 32
        BevelOuter = bvLowered
        TabOrder = 8
        object Label19: TLabel
          Left = 32
          Top = 4
          Width = 24
          Height = 13
          Caption = '____'
        end
        object Label20: TLabel
          Left = 72
          Top = 4
          Width = 24
          Height = 13
          Caption = '____'
        end
        object Label21: TLabel
          Left = 97
          Top = 9
          Width = 6
          Height = 13
          Caption = '>'
        end
        object rBreitpfeilDrehungFuss: TRadioButton
          Left = 16
          Top = 8
          Width = 17
          Height = 17
          Checked = True
          TabOrder = 0
          TabStop = True
          OnClick = cBreitpfeilXKomponenteChange
        end
        object rBreitpfeilDrehungMitte: TRadioButton
          Left = 60
          Top = 8
          Width = 17
          Height = 17
          TabOrder = 1
          OnClick = cBreitpfeilXKomponenteChange
        end
      end
      object eBreitpfeilFaktorX: TEdit
        Left = 221
        Top = 5
        Width = 39
        Height = 21
        TabOrder = 1
        Text = '1.000'
        OnChange = cBreitpfeilXKomponenteChange
        OnKeyPress = eBreitpfeilFaktorXKeyPress
      end
      object eBreitpfeilFaktorY: TEdit
        Left = 221
        Top = 34
        Width = 39
        Height = 21
        TabOrder = 3
        Text = '1.000'
        OnChange = cBreitpfeilXKomponenteChange
        OnKeyPress = eBreitpfeilFaktorXKeyPress
      end
      object eBreitpfeilFaktorBreite: TEdit
        Left = 221
        Top = 63
        Width = 39
        Height = 21
        TabOrder = 5
        Text = '1.000'
        OnChange = cBreitpfeilXKomponenteChange
        OnKeyPress = eBreitpfeilFaktorXKeyPress
      end
      object eBreitpfeilEditierbreite: TSpinEdit
        Left = 91
        Top = 92
        Width = 47
        Height = 25
        AutoSize = False
        Font.Charset = DEFAULT_CHARSET
        Font.Color = clWindowText
        Font.Height = -11
        Font.Name = 'MS Sans Serif'
        Font.Style = []
        MaxLength = 4
        MaxValue = 1000
        MinValue = 0
        ParentFont = False
        TabOrder = 6
        Value = 20
        OnChange = cBreitpfeilXKomponenteChange
      end
      object eBreitpfeilLaenge: TSpinEdit
        Left = 221
        Top = 92
        Width = 47
        Height = 25
        AutoSize = False
        Font.Charset = DEFAULT_CHARSET
        Font.Color = clWindowText
        Font.Height = -11
        Font.Name = 'MS Sans Serif'
        Font.Style = []
        MaxLength = 4
        MaxValue = 1000
        MinValue = 0
        ParentFont = False
        TabOrder = 7
        Value = 70
        OnChange = cBreitpfeilXKomponenteChange
      end
    end
    object tsBitmap: TTabSheet
      Caption = 'Bitmap'
      ImageIndex = 9
      OnShow = tsBitmapShow
      object bBitmapHorizontalGespiegelt: TSpeedButton
        Left = 8
        Top = 405
        Width = 130
        Height = 22
        AllowAllUp = True
        GroupIndex = 5
        Caption = '&Horizontal gespiegelt'
        Flat = True
        Glyph.Data = {
          EE000000424DEE000000000000007600000028000000100000000F0000000100
          0400000000007800000000000000000000001000000010000000000000000000
          80000080000000808000800000008000800080800000C0C0C000808080000000
          FF0000FF000000FFFF00FF000000FF00FF00FFFF0000FFFFFF00333333333333
          3333333333333333333333333333333333333333330330333333333330033003
          3333333009033090033330099900009990030999990990999990300999000099
          9003333009033090033333333003300333333333330330333333333333333333
          333333333333333333333333333333333333}
        Margin = 3
        OnClick = bBitmapHorizontalGespiegeltClick
      end
      object bBitmapVertikalGespiegelt: TSpeedButton
        Left = 138
        Top = 405
        Width = 130
        Height = 22
        AllowAllUp = True
        GroupIndex = 6
        Caption = '&Vertikal gespiegelt'
        Flat = True
        Glyph.Data = {
          F6000000424DF60000000000000076000000280000000F000000100000000100
          0400000000008000000000000000000000001000000000000000000000000000
          80000080000000808000800000008000800080800000C0C0C000808080000000
          FF0000FF000000FFFF00FF000000FF00FF00FFFF0000FFFFFF00333333303333
          3330333333090333333033333309033333303333309990333330333330999033
          3330333309999903333033300000000033303333330903333330333333090333
          3330333000000000333033330999990333303333309990333330333330999033
          3330333333090333333033333309033333303333333033333330}
        Margin = 3
        Spacing = 5
        OnClick = bBitmapHorizontalGespiegeltClick
      end
      object Panel1: TPanel
        Left = 8
        Top = 8
        Width = 465
        Height = 387
        BevelOuter = bvLowered
        TabOrder = 0
        object pBitmapBilder: TPaintBox
          Left = 2
          Top = 2
          Width = 461
          Height = 381
          OnMouseDown = pBitmapBilderMouseDown
          OnPaint = pBitmapBilderPaint
        end
      end
    end
    object tsrechteckkette: TTabSheet
      Caption = 'Rectangle'
      ImageIndex = 10
      OnShow = tsrechteckketteShow
      object Label22: TLabel
        Left = 8
        Top = 11
        Width = 99
        Height = 13
        Caption = 'Number of rectanlge:'
      end
      object Label23: TLabel
        Left = 8
        Top = 41
        Width = 124
        Height = 13
        Caption = '&Factor of rectangle length:'
        FocusControl = eRechteckketteFaktorLaenge
      end
      object Label24: TLabel
        Left = 126
        Top = 64
        Width = 54
        Height = 13
        Caption = '(0<=f<=1.5)'
      end
      object Label27: TLabel
        Left = 8
        Top = 88
        Width = 51
        Height = 13
        Caption = '&Line width:'
        FocusControl = cRechteckketteLiniendicke
      end
      object Label28: TLabel
        Left = 8
        Top = 117
        Width = 86
        Height = 13
        Caption = '&Rechtangle width:'
        FocusControl = cRechteckketteRechteckBreite
      end
      object eRechteckketteFaktorLaenge: TEdit
        Left = 134
        Top = 38
        Width = 54
        Height = 21
        TabOrder = 0
        Text = '1'
        OnChange = eRechteckketteAnzahlChange
        OnKeyPress = eBreitpfeilFaktorXKeyPress
      end
      object cRechteckketteLiniendicke: TComboBox
        Left = 96
        Top = 85
        Width = 60
        Height = 21
        Style = csDropDownList
        ItemHeight = 0
        TabOrder = 1
        OnChange = eRechteckketteAnzahlChange
        OnKeyPress = CRVBreiteKeyPress
      end
      object cRechteckketteRechteckBreite: TComboBox
        Left = 96
        Top = 114
        Width = 60
        Height = 21
        ItemHeight = 0
        TabOrder = 2
        OnChange = eRechteckketteAnzahlChange
        OnKeyPress = CRVBreiteKeyPress
      end
      object crechteckketteanzahl: TComboBox
        Left = 134
        Top = 8
        Width = 54
        Height = 21
        ItemHeight = 0
        MaxLength = 20
        TabOrder = 3
        OnChange = eRechteckketteAnzahlChange
      end
    end
    object tsRVP3: TTabSheet
      Caption = 'P3'
      ImageIndex = 11
      OnShow = tsRVP3Show
      object lRVx: TLabel
        Left = 9
        Top = 104
        Width = 64
        Height = 13
        Caption = 'x-c&omponent:'
        FocusControl = cRVX
      end
      object lRVy: TLabel
        Left = 9
        Top = 136
        Width = 64
        Height = 13
        Caption = 'y-co&mponent:'
        FocusControl = cRVY
      end
      object Label32: TLabel
        Left = 194
        Top = 104
        Width = 33
        Height = 13
        Caption = '&Factor:'
        FocusControl = eRVFaktorX
      end
      object Label33: TLabel
        Left = 194
        Top = 136
        Width = 33
        Height = 13
        Caption = 'F&actor:'
        FocusControl = eRVFaktorY
      end
      object Label7: TLabel
        Left = 8
        Top = 8
        Width = 89
        Height = 13
        Caption = 'Coordinate system:'
      end
      object rRVPolar: TRadioButton
        Left = 16
        Top = 52
        Width = 137
        Height = 17
        Caption = '&Polar (r, phi)'
        TabOrder = 1
        OnClick = rRVKartesischClick
      end
      object cRVWinkelSummieren: TCheckBox
        Left = 8
        Top = 78
        Width = 105
        Height = 17
        Caption = '&Sum the angles'
        TabOrder = 2
        OnClick = rRVKartesischClick
      end
      object cRVX: TComboBox
        Left = 93
        Top = 101
        Width = 89
        Height = 21
        ItemHeight = 0
        MaxLength = 20
        TabOrder = 3
        OnChange = rRVKartesischClick
      end
      object cRVY: TComboBox
        Left = 93
        Top = 133
        Width = 89
        Height = 21
        ItemHeight = 0
        MaxLength = 20
        TabOrder = 5
        OnChange = rRVKartesischClick
      end
      object eRVFaktorY: TEdit
        Left = 231
        Top = 133
        Width = 39
        Height = 21
        TabOrder = 6
        Text = '1.000'
        OnChange = rRVKartesischClick
        OnKeyPress = eBreitpfeilFaktorXKeyPress
      end
      object eRVFaktorX: TEdit
        Left = 231
        Top = 101
        Width = 39
        Height = 21
        TabOrder = 4
        Text = '1.000'
        OnChange = rRVKartesischClick
        OnKeyPress = eBreitpfeilFaktorXKeyPress
      end
      object rRVKartesisch: TRadioButton
        Left = 16
        Top = 28
        Width = 163
        Height = 17
        Caption = '&Cartesian (x, y)'
        Checked = True
        TabOrder = 0
        TabStop = True
        OnClick = rRVKartesischClick
      end
    end
    object tsVektor: TTabSheet
      Caption = 'Vector'
      ImageIndex = 12
      OnShow = tsVektorShow
      object Label36: TLabel
        Left = 8
        Top = 8
        Width = 37
        Height = 13
        Caption = 'Display:'
      end
      object bVektorNormal: TSpeedButton
        Left = 8
        Top = 32
        Width = 232
        Height = 22
        GroupIndex = 8
        Caption = '&Normal without foot'
        Flat = True
        Margin = 3
        OnClick = bVektorNormalClick
      end
      object bVektorDoppelt: TSpeedButton
        Left = 8
        Top = 76
        Width = 232
        Height = 22
        GroupIndex = 8
        Caption = '&Double with foot and fill color'
        Flat = True
        Margin = 3
        OnClick = bVektorNormalClick
      end
      object bVektorNormalMitFuss: TSpeedButton
        Left = 8
        Top = 54
        Width = 232
        Height = 22
        GroupIndex = 8
        Caption = 'Normal with &foot'
        Flat = True
        Margin = 3
        OnClick = bVektorNormalClick
      end
    end
    object tsReihenvektor: TTabSheet
      Caption = 'Vector chain'
      ImageIndex = 13
      OnShow = tsReihenvektorShow
      object Label25: TLabel
        Left = 8
        Top = 11
        Width = 96
        Height = 13
        Caption = 'Amount of elements:'
      end
      object Label29: TLabel
        Left = 167
        Top = 35
        Width = 62
        Height = 13
        Caption = 'Single vector'
      end
      object Panel3: TPanel
        Left = 8
        Top = 107
        Width = 329
        Height = 107
        BevelOuter = bvLowered
        TabOrder = 1
        object Label34: TLabel
          Left = 162
          Top = 12
          Width = 31
          Height = 13
          Caption = 'Width:'
          FocusControl = cRVResVektorBreite
        end
        object Label35: TLabel
          Left = 232
          Top = 12
          Width = 27
          Height = 13
          Caption = 'Color:'
          FocusControl = cRVResVektorFarbe
        end
        object bRVResVektorFarbe: TSpeedButton
          Left = 298
          Top = 29
          Width = 21
          Height = 21
          Flat = True
          OnClick = bRVResVektorFarbeClick
        end
        object bRVSSFarbe: TSpeedButton
          Left = 298
          Top = 53
          Width = 21
          Height = 21
          Flat = True
          OnClick = bRVSSFarbeClick
        end
        object bRVFFFarbe: TSpeedButton
          Left = 298
          Top = 77
          Width = 21
          Height = 21
          Flat = True
          OnClick = bRVFFFarbeClick
        end
        object cRVVektorkette: TCheckBox
          Left = 8
          Top = 8
          Width = 97
          Height = 17
          Caption = 'Vector &chain'
          TabOrder = 0
          OnClick = cRVAnzahlChange
        end
        object cRVResVektor: TCheckBox
          Left = 8
          Top = 32
          Width = 123
          Height = 17
          Caption = '&resultant vector'
          TabOrder = 1
          OnClick = cRVSpitzeClick
        end
        object cRVResVektorBreite: TComboBox
          Left = 162
          Top = 29
          Width = 60
          Height = 21
          ItemHeight = 0
          TabOrder = 2
          OnChange = cRVSpitzeClick
          OnKeyPress = CRVBreiteKeyPress
        end
        object cRVResVektorFarbe: TComboBox
          Left = 232
          Top = 29
          Width = 66
          Height = 21
          Style = csDropDownList
          DropDownCount = 9
          ItemHeight = 0
          TabOrder = 3
          OnChange = cRVSpitzeClick
          OnClick = cRVResVektorFarbeClick
        end
        object cRVSpitzeZuSpitze: TCheckBox
          Left = 8
          Top = 56
          Width = 153
          Height = 17
          Caption = '&line from peak to peak'
          TabOrder = 4
          OnClick = cRVSpitzeClick
        end
        object cRVFussZuFuss: TCheckBox
          Left = 8
          Top = 80
          Width = 137
          Height = 17
          Caption = 'line from foot to foot'
          TabOrder = 7
          OnClick = cRVSpitzeClick
        end
        object cRVFFBreite: TComboBox
          Left = 162
          Top = 77
          Width = 60
          Height = 21
          ItemHeight = 0
          TabOrder = 8
          OnChange = cRVSpitzeClick
          OnKeyPress = CRVBreiteKeyPress
        end
        object cRVSSBreite: TComboBox
          Left = 162
          Top = 53
          Width = 60
          Height = 21
          ItemHeight = 0
          TabOrder = 5
          OnChange = cRVSpitzeClick
          OnKeyPress = CRVBreiteKeyPress
        end
        object cRVSSFarbe: TComboBox
          Left = 232
          Top = 53
          Width = 66
          Height = 21
          Style = csDropDownList
          DropDownCount = 9
          ItemHeight = 0
          TabOrder = 6
          OnChange = cRVSpitzeClick
          OnClick = cRVSSFarbeClick
        end
        object cRVFFFarbe: TComboBox
          Left = 232
          Top = 77
          Width = 66
          Height = 21
          Style = csDropDownList
          DropDownCount = 9
          ItemHeight = 0
          TabOrder = 9
          OnChange = cRVSpitzeClick
          OnClick = cRVFFFarbeClick
        end
      end
      object Panel4: TPanel
        Left = 8
        Top = 40
        Width = 329
        Height = 58
        BevelOuter = bvLowered
        TabOrder = 0
        object Label26: TLabel
          Left = 162
          Top = 12
          Width = 31
          Height = 13
          Caption = 'Width:'
          FocusControl = CRVBreite
        end
        object bRVFarbe: TSpeedButton
          Left = 298
          Top = 29
          Width = 21
          Height = 21
          Flat = True
          OnClick = bRVFarbeClick
        end
        object Label1: TLabel
          Left = 232
          Top = 12
          Width = 27
          Height = 13
          Caption = '&Color:'
          FocusControl = cRVFarbe
        end
        object Bevel2: TBevel
          Left = 152
          Top = 1
          Width = 2
          Height = 56
          Shape = bsLeftLine
        end
        object Label37: TLabel
          Left = 159
          Top = -5
          Width = 68
          Height = 13
          Caption = ' Single vector '
        end
        object cRVSpitze: TCheckBox
          Left = 8
          Top = 8
          Width = 137
          Height = 17
          Caption = 'Show &peak of vectors'
          TabOrder = 0
          OnClick = cRVSpitzeClick
        end
        object cRVFuss: TCheckBox
          Left = 8
          Top = 32
          Width = 129
          Height = 17
          Caption = 'Show &foot of vectors'
          TabOrder = 1
          OnClick = cRVSpitzeClick
        end
        object CRVBreite: TComboBox
          Left = 162
          Top = 29
          Width = 60
          Height = 21
          ItemHeight = 0
          TabOrder = 2
          OnChange = cRVSpitzeClick
          OnKeyPress = CRVBreiteKeyPress
        end
        object cRVFarbe: TComboBox
          Left = 232
          Top = 29
          Width = 66
          Height = 21
          Style = csDropDownList
          DropDownCount = 9
          ItemHeight = 0
          TabOrder = 3
          OnChange = cRVSpitzeClick
          OnClick = cRVFarbeClick
        end
      end
      object cRVAnzahl: TComboBox
        Left = 112
        Top = 8
        Width = 105
        Height = 21
        ItemHeight = 0
        MaxLength = 20
        TabOrder = 2
        OnChange = cRVAnzahlChange
      end
      object GroupBox1: TGroupBox
        Left = 8
        Top = 218
        Width = 329
        Height = 95
        Caption = ' Bitmap on the peaks'
        TabOrder = 3
        object bRVBitmapZuweisen: TSpeedButton
          Left = 8
          Top = 16
          Width = 104
          Height = 22
          AllowAllUp = True
          Caption = '&Assign'
          Flat = True
          Glyph.Data = {
            36010000424D3601000000000000760000002800000011000000100000000100
            040000000000C000000000000000000000001000000000000000000000000000
            80000080000000808000800000008000800080800000C0C0C000808080000000
            FF0000FF000000FFFF00FF000000FF00FF00FFFF0000FFFFFF00555555555555
            555550000000555555555555555550000000800000000000005550000000007B
            7B7B7B7B7B05500000000F07B7B7B7B7B705500000000B0B7B7B7B7B7B705000
            00000FB0B7B7B7B7B7B0500000000BF07B7B7B7B7B7B000000000FBF000007B7
            B7B7000000000BFBFBFBF0000000500000000FBFBFBFBFBFB055500000000BFB
            FBFBFBFBF055500000000FBFBF00000005555000000050000055555555555000
            0000555555555555555550000000555555555555555550000000}
          Margin = 3
          OnClick = bRVBitmapZuweisenClick
        end
        object bRVBitmapLoeschen: TSpeedButton
          Left = 112
          Top = 16
          Width = 104
          Height = 22
          AllowAllUp = True
          Caption = 'Delete'
          Flat = True
          Glyph.Data = {
            76010000424D7601000000000000760000002800000020000000100000000100
            04000000000000010000120B0000120B00001000000000000000000000000000
            800000800000008080008000000080008000808000007F7F7F00BFBFBF000000
            FF0000FF000000FFFF00FF000000FF00FF00FFFF0000FFFFFF00333000000000
            3333333777777777F3333330F777777033333337F3F3F3F7F3333330F0808070
            33333337F7F7F7F7F3333330F080707033333337F7F7F7F7F3333330F0808070
            33333337F7F7F7F7F3333330F080707033333337F7F7F7F7F3333330F0808070
            333333F7F7F7F7F7F3F33030F080707030333737F7F7F7F7F7333300F0808070
            03333377F7F7F7F773333330F080707033333337F7F7F7F7F333333070707070
            33333337F7F7F7F7FF3333000000000003333377777777777F33330F88877777
            0333337FFFFFFFFF7F3333000000000003333377777777777333333330777033
            3333333337FFF7F3333333333000003333333333377777333333}
          Margin = 3
          NumGlyphs = 2
          OnClick = bRVBitmapLoeschenClick
        end
        object bRVHorizontalGespiegelt: TSpeedButton
          Left = 8
          Top = 38
          Width = 156
          Height = 22
          AllowAllUp = True
          GroupIndex = 5
          Caption = '&Flip horizontal'
          Flat = True
          Glyph.Data = {
            EE000000424DEE000000000000007600000028000000100000000F0000000100
            0400000000007800000000000000000000001000000010000000000000000000
            80000080000000808000800000008000800080800000C0C0C000808080000000
            FF0000FF000000FFFF00FF000000FF00FF00FFFF0000FFFFFF00333333333333
            3333333333333333333333333333333333333333330330333333333330033003
            3333333009033090033330099900009990030999990990999990300999000099
            9003333009033090033333333003300333333333330330333333333333333333
            333333333333333333333333333333333333}
          Margin = 3
          OnClick = bRVHorizontalGespiegeltClick
        end
        object bRVVertikalGespiegelt: TSpeedButton
          Left = 164
          Top = 38
          Width = 156
          Height = 22
          AllowAllUp = True
          GroupIndex = 6
          Caption = '&Flip vertical'
          Flat = True
          Glyph.Data = {
            F6000000424DF60000000000000076000000280000000F000000100000000100
            0400000000008000000000000000000000001000000000000000000000000000
            80000080000000808000800000008000800080800000C0C0C000808080000000
            FF0000FF000000FFFF00FF000000FF00FF00FFFF0000FFFFFF00333333303333
            3330333333090333333033333309033333303333309990333330333330999033
            3330333309999903333033300000000033303333330903333330333333090333
            3330333000000000333033330999990333303333309990333330333330999033
            3330333333090333333033333309033333303333333033333330}
          Margin = 3
          Spacing = 5
          OnClick = bRVHorizontalGespiegeltClick
        end
        object bRVBitmapExportieren: TSpeedButton
          Left = 216
          Top = 16
          Width = 104
          Height = 22
          AllowAllUp = True
          Caption = '&Export'
          Flat = True
          Glyph.Data = {
            F6000000424DF600000000000000760000002800000010000000100000000100
            0400000000008000000000000000000000001000000000000000000000000000
            80000080000000808000800000008000800080800000C0C0C000808080000000
            FF0000FF000000FFFF00FF000000FF00FF00FFFF0000FFFFFF00555555555555
            5555580000000000008550CC08CCF770CC0550CC08CCF770CC0550CC07887770
            CC0550CC60000006CC0550CCCCCCCCCCCC0550C6000000006C0550C0FFFFFFFF
            0C0550C0FFFFFFFF0C0550C0FFFFFFFF0C0550C0FFFFFFFF0C055000FFFFFFFF
            000550C0FFFFFFFF0C0558000000000000855555555555555555}
          Margin = 3
          OnClick = bRVBitmapExportierenClick
        end
        object lRVBitmapXUrsprung: TLabel
          Left = 8
          Top = 64
          Width = 36
          Height = 13
          Caption = '&x-origin:'
          FocusControl = eRVBitmapXUrsprung
        end
        object lRVBitmapYUrsprung: TLabel
          Left = 164
          Top = 64
          Width = 36
          Height = 13
          Caption = '&y-origin:'
          FocusControl = eRVBitmapYUrsprung
        end
        object eRVBitmapXUrsprung: TSpinEdit
          Left = 50
          Top = 61
          Width = 47
          Height = 25
          AutoSize = False
          Font.Charset = DEFAULT_CHARSET
          Font.Color = clWindowText
          Font.Height = -11
          Font.Name = 'MS Sans Serif'
          Font.Style = []
          MaxLength = 4
          MaxValue = 0
          MinValue = 0
          ParentFont = False
          TabOrder = 0
          Value = 0
          OnChange = cRVSpitzeClick
        end
        object eRVBitmapYUrsprung: TSpinEdit
          Left = 206
          Top = 61
          Width = 47
          Height = 25
          AutoSize = False
          Font.Charset = DEFAULT_CHARSET
          Font.Color = clWindowText
          Font.Height = -11
          Font.Name = 'MS Sans Serif'
          Font.Style = []
          MaxLength = 4
          MaxValue = 0
          MinValue = 0
          ParentFont = False
          TabOrder = 1
          Value = 0
          OnChange = cRVSpitzeClick
        end
      end
    end
    object tsSkala: TTabSheet
      Caption = 'Scale'
      ImageIndex = 14
      OnShow = tsSkalaShow
      object lSkalaReferenzName: TLabel
        Left = 8
        Top = 11
        Width = 90
        Height = 13
        Caption = 'Re&ference element'
        FocusControl = cSkalaReferenzName
      end
      object bSkalaWaehlen: TSpeedButton
        Left = 8
        Top = 37
        Width = 87
        Height = 21
        AllowAllUp = True
        Caption = '&Choose'
        Flat = True
        Glyph.Data = {
          26050000424D260500000000000036040000280000000F0000000F0000000100
          080000000000F000000000000000000000000001000000000000000000004000
          000080000000FF000000002000004020000080200000FF200000004000004040
          000080400000FF400000006000004060000080600000FF600000008000004080
          000080800000FF80000000A0000040A0000080A00000FFA0000000C0000040C0
          000080C00000FFC0000000FF000040FF000080FF0000FFFF0000000020004000
          200080002000FF002000002020004020200080202000FF202000004020004040
          200080402000FF402000006020004060200080602000FF602000008020004080
          200080802000FF80200000A0200040A0200080A02000FFA0200000C0200040C0
          200080C02000FFC0200000FF200040FF200080FF2000FFFF2000000040004000
          400080004000FF004000002040004020400080204000FF204000004040004040
          400080404000FF404000006040004060400080604000FF604000008040004080
          400080804000FF80400000A0400040A0400080A04000FFA0400000C0400040C0
          400080C04000FFC0400000FF400040FF400080FF4000FFFF4000000060004000
          600080006000FF006000002060004020600080206000FF206000004060004040
          600080406000FF406000006060004060600080606000FF606000008060004080
          600080806000FF80600000A0600040A0600080A06000FFA0600000C0600040C0
          600080C06000FFC0600000FF600040FF600080FF6000FFFF6000000080004000
          800080008000FF008000002080004020800080208000FF208000004080004040
          800080408000FF408000006080004060800080608000FF608000008080004080
          800080808000FF80800000A0800040A0800080A08000FFA0800000C0800040C0
          800080C08000FFC0800000FF800040FF800080FF8000FFFF80000000A0004000
          A0008000A000FF00A0000020A0004020A0008020A000FF20A0000040A0004040
          A0008040A000FF40A0000060A0004060A0008060A000FF60A0000080A0004080
          A0008080A000FF80A00000A0A00040A0A00080A0A000FFA0A00000C0A00040C0
          A00080C0A000FFC0A00000FFA00040FFA00080FFA000FFFFA0000000C0004000
          C0008000C000FF00C0000020C0004020C0008020C000FF20C0000040C0004040
          C0008040C000FF40C0000060C0004060C0008060C000FF60C0000080C0004080
          C0008080C000FF80C00000A0C00040A0C00080A0C000FFA0C00000C0C00040C0
          C00080C0C000FFC0C00000FFC00040FFC00080FFC000FFFFC0000000FF004000
          FF008000FF00FF00FF000020FF004020FF008020FF00FF20FF000040FF004040
          FF008040FF00FF40FF000060FF004060FF008060FF00FF60FF000080FF004080
          FF008080FF00FF80FF0000A0FF0040A0FF0080A0FF00FFA0FF0000C0FF0040C0
          FF0080C0FF00FFC0FF0000FFFF0040FFFF0080FFFF00FFFFFF00E2E2E2E2E2E2
          E200E2E2E2E2E2E2E200E2E2E2E2E2E2E200E2E2E2E2E2E2E200E2E2E2E2E2E2
          E200E2E2E2E2E2E2E200E2E2E2E2E2E2E200E2E2E2E2E2E2E200E2E2E2E2E2E2
          E200E2E2E2E2E2E2E200E2E2E2E2E2E2E200E2E2E2E2E2E2E200E2E2E2E2E2E2
          E200E2E2E2E2E2E2E20000000000000000000000000000000000E2E2E2E2E2E2
          E200E2E2E2E2E2E2E200E2E2E2E2E2E2E200E2E2E2E2E2E2E200E2E2E2E2E2E2
          E200E2E2E2E2E2E2E200E2E2E2E2E2E2E200E2E2E2E2E2E2E200E2E2E2E2E2E2
          E200E2E2E2E2E2E2E200E2E2E2E2E2E2E200E2E2E2E2E2E2E200E2E2E2E2E2E2
          E200E2E2E2E2E2E2E200}
        Margin = 3
        OnClick = bSkalaWaehlenClick
      end
      object lSkalaReferenzPunkt: TLabel
        Left = 99
        Top = 40
        Width = 27
        Height = 13
        Caption = '&Point:'
        FocusControl = cSkalaReferenzPunkt
      end
      object bSkalaElementnamenZeigen: TSpeedButton
        Left = 8
        Top = 67
        Width = 113
        Height = 21
        AllowAllUp = True
        GroupIndex = 20
        Caption = 'Show element name'
        Flat = True
        Margin = 3
        OnClick = frP1bAbsolutElementnamenZeigenClick
      end
      object lSkalaStrichAbstand: TLabel
        Left = 259
        Top = 32
        Width = 119
        Height = 13
        Caption = '&Subdivision displacement'
        FocusControl = eSkalaStrichAbstand
      end
      object Bevel3: TBevel
        Left = 232
        Top = 0
        Width = 2
        Height = 177
        Shape = bsLeftLine
      end
      object cSkalaReferenzName: TComboBox
        Left = 99
        Top = 8
        Width = 126
        Height = 21
        Style = csDropDownList
        ItemHeight = 0
        MaxLength = 20
        TabOrder = 0
        OnChange = cSkalaReferenzNameChange
      end
      object cSkalaReferenzPunkt: TComboBox
        Left = 134
        Top = 37
        Width = 91
        Height = 21
        Style = csDropDownList
        ItemHeight = 0
        MaxLength = 20
        TabOrder = 1
        OnChange = cSkalaReferenzPunktChange
      end
      object eSkalaStrichAbstand: TEdit
        Left = 386
        Top = 29
        Width = 39
        Height = 21
        TabOrder = 2
        Text = '0.000'
        OnChange = eSkalaStrichAbstandChange
        OnKeyPress = eBreitpfeilFaktorXKeyPress
      end
      object cSkalaAutomatischeUnterteilung: TCheckBox
        Left = 241
        Top = 8
        Width = 185
        Height = 17
        Caption = 'Au&tomatic scale subdivision'
        Checked = True
        State = cbChecked
        TabOrder = 3
        OnClick = cSkalaAutomatischeUnterteilungClick
      end
      object xSkalaRichtung: TGroupBox
        Left = 8
        Top = 128
        Width = 217
        Height = 41
        Caption = ' Coordinate (Cartesian) '
        TabOrder = 4
        object rSkalaXR: TRadioButton
          Left = 8
          Top = 16
          Width = 33
          Height = 17
          Caption = '&x'
          Checked = True
          TabOrder = 0
          TabStop = True
          OnClick = eSkalaStrichAbstandChange
        end
        object rSkalaYP: TRadioButton
          Left = 56
          Top = 16
          Width = 33
          Height = 17
          Caption = '&y'
          TabOrder = 1
          OnClick = eSkalaStrichAbstandChange
        end
      end
      object xSkalaEinheitPosition: TGroupBox
        Left = 241
        Top = 128
        Width = 217
        Height = 41
        Caption = ' Position of unit'
        TabOrder = 5
        object rSkalaObenLinks: TRadioButton
          Left = 8
          Top = 16
          Width = 81
          Height = 17
          Caption = 'above / left'
          TabOrder = 0
          OnClick = eSkalaStrichAbstandChange
        end
        object rSkalaUntenRechts: TRadioButton
          Left = 112
          Top = 16
          Width = 97
          Height = 17
          Caption = 'under/ right'
          Checked = True
          TabOrder = 1
          TabStop = True
          OnClick = eSkalaStrichAbstandChange
        end
      end
      object xSkalaOptionen: TGroupBox
        Left = 241
        Top = 56
        Width = 217
        Height = 65
        Caption = 'While the project runs'
        TabOrder = 6
        object cSkalaNullZeichnen: TCheckBox
          Left = 8
          Top = 16
          Width = 145
          Height = 17
          Caption = 'Always keep 0 in the scale'
          TabOrder = 0
          OnClick = eSkalaStrichAbstandChange
        end
        object cSkalaUnterteilungMehrZeichnen: TCheckBox
          Left = 8
          Top = 40
          Width = 201
          Height = 17
          Caption = 'Always display one subdivision more'
          TabOrder = 1
          OnClick = eSkalaStrichAbstandChange
        end
      end
    end
    object tsVideo: TTabSheet
      Caption = 'Video'
      ImageIndex = 15
      OnShow = tsVideoShow
      object lVideo: TLabel
        Left = 8
        Top = 8
        Width = 48
        Height = 13
        Caption = 'File name:'
      end
      object bVideoZuweisen: TSpeedButton
        Left = 8
        Top = 24
        Width = 104
        Height = 22
        AllowAllUp = True
        Caption = '&Assign'
        Flat = True
        Glyph.Data = {
          36010000424D3601000000000000760000002800000011000000100000000100
          040000000000C000000000000000000000001000000000000000000000000000
          80000080000000808000800000008000800080800000C0C0C000808080000000
          FF0000FF000000FFFF00FF000000FF00FF00FFFF0000FFFFFF00555555555555
          555550000000555555555555555550000000800000000000005550000000007B
          7B7B7B7B7B05500000000F07B7B7B7B7B705500000000B0B7B7B7B7B7B705000
          00000FB0B7B7B7B7B7B0500000000BF07B7B7B7B7B7B000000000FBF000007B7
          B7B7000000000BFBFBFBF0000000500000000FBFBFBFBFBFB055500000000BFB
          FBFBFBFBF055500000000FBFBF00000005555000000050000055555555555000
          0000555555555555555550000000555555555555555550000000}
        Margin = 3
        OnClick = bVideoZuweisenClick
      end
      object lFPS: TLabel
        Left = 118
        Top = 29
        Width = 85
        Height = 13
        Caption = 'x Frames pro Sec.'
      end
      object lFrames: TLabel
        Left = 219
        Top = 29
        Width = 58
        Height = 13
        Caption = 'x Frames; ys'
      end
      object lFrame: TLabel
        Left = 219
        Top = 48
        Width = 53
        Height = 13
        Caption = 'Frame x; ys'
      end
      object bRewind: TSpeedButton
        Left = 86
        Top = 46
        Width = 26
        Height = 22
        AllowAllUp = True
        GroupIndex = 4
        Flat = True
        Glyph.Data = {
          76010000424D7601000000000000760000002800000020000000100000000100
          04000000000000010000130B0000130B00001000000000000000000000000000
          80000080000000808000800000008000800080800000C0C0C000808080000000
          FF0000FF000000FFFF00FF000000FF00FF00FFFF0000FFFFFF00333333333333
          33333333333333333333EEEEEEEEEEEEEEE333FFFFFFFFFFFFF3E00000000000
          00E338888888888888F3E0F88888888880E338F33333333338F3E0F333333333
          80E338F33333333338F3E0F33333333380E338F3333F333F38F3E0F333033303
          80E338F3338F338F38F3E0F33003300380E338F3388F388F38F3E0F300030003
          80E338F3888F888F38F3E0F33003300380E338F3388F388F38F3E0F333033303
          80E338F33383338338F3E0F33333333380E338F33333333338F3E0F333333333
          80E338F33333333338F3E0FFFFFFFFFFF0E338FFFFFFFFFFF8F3E00000000000
          00E33888888888888833EEEEEEEEEEEEEEE33333333333333333}
        NumGlyphs = 2
        OnClick = bRewindClick
      end
      object bStepVor: TSpeedButton
        Left = 60
        Top = 46
        Width = 26
        Height = 22
        AllowAllUp = True
        GroupIndex = 3
        Flat = True
        Glyph.Data = {
          76010000424D7601000000000000760000002800000020000000100000000100
          04000000000000010000130B0000130B00001000000000000000000000000000
          800000800000008080008000000080008000808000007F7F7F00BFBFBF000000
          FF0000FF000000FFFF00FF000000FF00FF00FFFF0000FFFFFF00333333333333
          33333333333333333333EEEEEEEEEEEEEEE333FFFFFFFFFFFFF3E00000000000
          00E337777777777777F3E0F77777777770E337F33333333337F3E0F333333333
          70E337F33333333337F3E0F33333333370E337F333FF3F3337F3E0F330030333
          70E337F3377F7FF337F3E0F33003003370E337F3377F77FF37F3E0F330030003
          70E337F3377F777337F3E0F33003003370E337F3377F773337F3E0F330030333
          70E337F33773733337F3E0F33333333370E337F33333333337F3E0F333333333
          70E337F33333333337F3E0FFFFFFFFFFF0E337FFFFFFFFFFF7F3E00000000000
          00E33777777777777733EEEEEEEEEEEEEEE33333333333333333}
        NumGlyphs = 2
        OnClick = bStepVorClick
      end
      object bStepZurueck: TSpeedButton
        Left = 34
        Top = 46
        Width = 26
        Height = 22
        AllowAllUp = True
        GroupIndex = 2
        Flat = True
        Glyph.Data = {
          76010000424D7601000000000000760000002800000020000000100000000100
          04000000000000010000130B0000130B00001000000000000000000000000000
          800000800000008080008000000080008000808000007F7F7F00BFBFBF000000
          FF0000FF000000FFFF00FF000000FF00FF00FFFF0000FFFFFF00333333333333
          33333333333333333333EEEEEEEEEEEEEEE333FFFFFFFFFFFFF3E00000000000
          00E337777777777777F3E0F77777777770E337F33333333337F3E0F333333333
          70E337F33333333337F3E0F33333333370E337F3333F3FF337F3E0F333030033
          70E337F3337F77F337F3E0F33003003370E337F3377F77F337F3E0F300030033
          70E337F3777F77F337F3E0F33003003370E337F3377F77F337F3E0F333030033
          70E337F33373773337F3E0F33333333370E337F33333333337F3E0F333333333
          70E337F33333333337F3E0FFFFFFFFFFF0E337FFFFFFFFFFF7F3E00000000000
          00E33777777777777733EEEEEEEEEEEEEEE33333333333333333}
        NumGlyphs = 2
        OnClick = bStepZurueckClick
      end
      object bPlay: TSpeedButton
        Left = 8
        Top = 46
        Width = 26
        Height = 22
        AllowAllUp = True
        GroupIndex = 1
        Flat = True
        Glyph.Data = {
          76010000424D7601000000000000760000002800000020000000100000000100
          04000000000000010000130B0000130B00001000000000000000000000000000
          800000800000008080008000000080008000808000007F7F7F00BFBFBF000000
          FF0000FF000000FFFF00FF000000FF00FF00FFFF0000FFFFFF00333333333333
          33333333333333333333EEEEEEEEEEEEEEE333FFFFFFFFFFFFF3E00000000000
          00E337777777777777F3E0F77777777770E337F33333333337F3E0F333333333
          70E337F3333F333337F3E0F33303333370E337F3337FF33337F3E0F333003333
          70E337F33377FF3337F3E0F33300033370E337F333777FF337F3E0F333000033
          70E337F33377773337F3E0F33300033370E337F33377733337F3E0F333003333
          70E337F33377333337F3E0F33303333370E337F33373333337F3E0F333333333
          70E337F33333333337F3E0FFFFFFFFFFF0E337FFFFFFFFFFF7F3E00000000000
          00E33777777777777733EEEEEEEEEEEEEEE33333333333333333}
        NumGlyphs = 2
        OnClick = bPlayClick
      end
      object lVideoBreite: TLabel
        Left = 118
        Top = 112
        Width = 31
        Height = 13
        Caption = '&Width:'
        Enabled = False
        FocusControl = eVideoBreite
      end
      object lVideoHoehe: TLabel
        Left = 219
        Top = 112
        Width = 34
        Height = 13
        Caption = '&Height:'
        Enabled = False
        FocusControl = eVideoHoehe
      end
      object Label30: TLabel
        Left = 8
        Top = 79
        Width = 54
        Height = 13
        Caption = '&Start frame:'
        FocusControl = eVideoStartFrame
      end
      object bVideoStartFrameUebernehmen: TSpeedButton
        Left = 121
        Top = 76
        Width = 88
        Height = 25
        AllowAllUp = True
        Caption = '&Take over'
        Flat = True
        Glyph.Data = {
          76010000424D7601000000000000760000002800000020000000100000000100
          04000000000000010000120B0000120B00001000000000000000000000000000
          800000800000008080008000000080008000808000007F7F7F00BFBFBF000000
          FF0000FF000000FFFF00FF000000FF00FF00FFFF0000FFFFFF00333333333333
          33333333333333333333333333333333333333FF333333333333300333333333
          33333773FF33333333333090033333333333373773FF33333333330990033333
          3333337F3773FF33333333099990033333333373F33773FFF333333099999007
          33333337F33337773333333099999903333333373F3333733333333309999033
          333333337F3337F333333333099990733333333373F3F77F3333333330900907
          3333333337F77F77F33333333003709073333333377377F77F33333337333709
          073333333733377F77F33333333333709033333333333377F7F3333333333337
          0733333333333337773333333333333333333333333333333333}
        Margin = 3
        NumGlyphs = 2
        OnClick = bVideoStartFrameUebernehmenClick
      end
      object tbVideoCounter: TTrackBar
        Left = 112
        Top = 46
        Width = 104
        Height = 22
        Max = 100
        Orientation = trHorizontal
        PageSize = 10
        Frequency = 10
        Position = 0
        SelEnd = 0
        SelStart = 0
        TabOrder = 0
        ThumbLength = 18
        TickMarks = tmBottomRight
        TickStyle = tsNone
        OnChange = tbVideoCounterChange
      end
      object cVideoOriginalgroesse: TCheckBox
        Left = 8
        Top = 111
        Width = 97
        Height = 17
        Caption = '&Original size'
        TabOrder = 1
        OnClick = cVideoOriginalgroesseClick
      end
      object eVideoBreite: TSpinEdit
        Left = 151
        Top = 109
        Width = 47
        Height = 25
        AutoSize = False
        Enabled = False
        Font.Charset = DEFAULT_CHARSET
        Font.Color = clWindowText
        Font.Height = -11
        Font.Name = 'MS Sans Serif'
        Font.Style = []
        MaxLength = 4
        MaxValue = 9999
        MinValue = 0
        ParentFont = False
        TabOrder = 2
        Value = 0
        OnChange = cVideoOriginalgroesseClick
      end
      object eVideoHoehe: TSpinEdit
        Left = 251
        Top = 109
        Width = 47
        Height = 25
        AutoSize = False
        Enabled = False
        Font.Charset = DEFAULT_CHARSET
        Font.Color = clWindowText
        Font.Height = -11
        Font.Name = 'MS Sans Serif'
        Font.Style = []
        MaxLength = 4
        MaxValue = 9999
        MinValue = 0
        ParentFont = False
        TabOrder = 3
        Value = 0
        OnChange = cVideoOriginalgroesseClick
      end
      object eVideoStartFrame: TSpinEdit
        Left = 68
        Top = 76
        Width = 53
        Height = 25
        AutoSize = False
        Enabled = False
        Font.Charset = DEFAULT_CHARSET
        Font.Color = clWindowText
        Font.Height = -11
        Font.Name = 'MS Sans Serif'
        Font.Style = []
        MaxLength = 4
        MaxValue = 99999
        MinValue = 0
        ParentFont = False
        TabOrder = 4
        Value = 0
        OnChange = cVideoOriginalgroesseClick
      end
    end
    object tsBreitpfeilNeu: TTabSheet
      Caption = 'Wide arrow'
      ImageIndex = 16
      OnShow = tsBreitpfeilNeuShow
      object Label31: TLabel
        Left = 184
        Top = 11
        Width = 33
        Height = 13
        Caption = 'Fac&tor:'
        FocusControl = eBreitpfeilNeuFaktorBreite
      end
      object Label38: TLabel
        Left = 8
        Top = 40
        Width = 63
        Height = 13
        Caption = '&Width to edit:'
        FocusControl = eBreitpfeilNeuEditierBreite
      end
      object Label40: TLabel
        Left = 8
        Top = 74
        Width = 77
        Height = 13
        Caption = '&Point of rotation:'
        FocusControl = rBreitpfeilNeuDrehungFuss
      end
      object Label44: TLabel
        Left = 8
        Top = 11
        Width = 72
        Height = 13
        Caption = '&Width given to:'
        FocusControl = cBreitpfeilNeuBreite
      end
      object cBreitpfeilNeuBreite: TComboBox
        Left = 83
        Top = 8
        Width = 89
        Height = 21
        ItemHeight = 0
        MaxLength = 20
        TabOrder = 0
        OnChange = cBreitpfeilNeuBreiteChange
      end
      object eBreitpfeilNeuFaktorBreite: TEdit
        Left = 221
        Top = 8
        Width = 39
        Height = 21
        TabOrder = 1
        Text = '1.000'
        OnChange = cBreitpfeilNeuBreiteChange
        OnKeyPress = eBreitpfeilFaktorXKeyPress
      end
      object eBreitpfeilNeuEditierBreite: TSpinEdit
        Left = 83
        Top = 37
        Width = 47
        Height = 25
        AutoSize = False
        Font.Charset = DEFAULT_CHARSET
        Font.Color = clWindowText
        Font.Height = -11
        Font.Name = 'MS Sans Serif'
        Font.Style = []
        MaxLength = 4
        MaxValue = 1000
        MinValue = 0
        ParentFont = False
        TabOrder = 2
        Value = 20
        OnChange = cBreitpfeilNeuBreiteChange
      end
      object eBreitpfeilNeuLaenge: TSpinEdit
        Left = 221
        Top = 37
        Width = 47
        Height = 25
        AutoSize = False
        Font.Charset = DEFAULT_CHARSET
        Font.Color = clWindowText
        Font.Height = -11
        Font.Name = 'MS Sans Serif'
        Font.Style = []
        MaxLength = 4
        MaxValue = 1000
        MinValue = 0
        ParentFont = False
        TabOrder = 3
        Value = 70
        OnChange = cBreitpfeilNeuBreiteChange
      end
      object pBreitpfeilNeuDrehung: TPanel
        Left = 99
        Top = 70
        Width = 119
        Height = 32
        BevelOuter = bvLowered
        TabOrder = 4
        object Label41: TLabel
          Left = 32
          Top = 4
          Width = 24
          Height = 13
          Caption = '____'
        end
        object Label42: TLabel
          Left = 72
          Top = 4
          Width = 24
          Height = 13
          Caption = '____'
        end
        object Label43: TLabel
          Left = 97
          Top = 9
          Width = 6
          Height = 13
          Caption = '>'
        end
        object rBreitpfeilNeuDrehungFuss: TRadioButton
          Left = 16
          Top = 8
          Width = 17
          Height = 17
          Checked = True
          TabOrder = 0
          TabStop = True
          OnClick = cBreitpfeilNeuBreiteChange
        end
        object rBreitpfeilNeuDrehungMitte: TRadioButton
          Left = 60
          Top = 8
          Width = 17
          Height = 17
          TabOrder = 1
          OnClick = cBreitpfeilNeuBreiteChange
        end
      end
      object cBreitpfeilNeuLaenge: TCheckBox
        Left = 159
        Top = 39
        Width = 58
        Height = 17
        Caption = 'Length:'
        TabOrder = 5
        OnClick = cBreitpfeilNeuBreiteChange
      end
    end
  end
  object babbruch: TButton
    Left = 98
    Top = 279
    Width = 75
    Height = 25
    Anchors = [akLeft, akBottom]
    BiDiMode = bdLeftToRight
    Cancel = True
    Caption = 'Cancel'
    ModalResult = 2
    ParentBiDiMode = False
    TabOrder = 2
    OnClick = babbruchClick
  end
  object bok: TButton
    Left = 8
    Top = 279
    Width = 75
    Height = 25
    Anchors = [akLeft, akBottom]
    Caption = 'OK'
    Default = True
    ModalResult = 1
    TabOrder = 3
  end
  object ldBenutzerBitmapZuweisen: TOpenPictureDialog
    Filter = 'Alle Dateien (*.*)|*.*|Bitmaps (*.bmp)|*.bmp'
    FilterIndex = 2
    Title = 'Assign bitmap'
    Left = 336
    Top = 280
  end
  object sdBenutzerBitmapExportieren: TSavePictureDialog
    Filter = 'Alle Dateien (*.*)|*.*|Bitmaps (*.bmp)|*.bmp'
    FilterIndex = 2
    Title = 'Export bitmap'
    Left = 416
    Top = 280
  end
  object VideoTimer: TTimer
    Enabled = False
    OnTimer = VideoTimerTimer
    Left = 304
    Top = 280
  end
  object VideoLadenDialog: TOpenDialog
    Filter = 'Alle Dateien (*.*)|*.*|AVI-Videos (*.avi)|*.avi'
    FilterIndex = 2
    Options = [ofEnableSizing]
    Title = 'Assign video'
    Left = 380
    Top = 281
  end
end
