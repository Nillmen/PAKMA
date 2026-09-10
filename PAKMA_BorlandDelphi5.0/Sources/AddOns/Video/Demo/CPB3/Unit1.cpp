//---------------------------------------------------------------------------
#include <vcl.h>
#pragma hdrstop

#include "Unit1.h"
//---------------------------------------------------------------------------
#pragma package(smart_init)
#pragma link "dcAVI"
#pragma resource "*.dfm"
TForm1 *Form1;
//---------------------------------------------------------------------------
__fastcall TForm1::TForm1(TComponent* Owner)
        : TForm(Owner)
{
}
//---------------------------------------------------------------------------

void __fastcall TForm1::Button1Click(TObject *Sender)
{
  DCAVIPlayer1->Active = !(DCAVIPlayer1->Active);
  Button1->Caption = (DCAVIPlayer1->Active)? "Stop" : "Start";
}
//---------------------------------------------------------------------------

void __fastcall TForm1::Button2Click(TObject *Sender)
{
  DCAVIPlayer2->Active = !(DCAVIPlayer2->Active);
  Button2->Caption = (DCAVIPlayer2->Active)? "Stop" : "Start";
}
//---------------------------------------------------------------------------

void __fastcall TForm1::CheckBox1Click(TObject *Sender)
{
  DCAVIPlayer2->Transparent = CheckBox1->Checked;
}
//---------------------------------------------------------------------------

void __fastcall TForm1::CheckBox2Click(TObject *Sender)
{
  DCAVIPlayer2->Stretch = CheckBox2->Checked;
}
//---------------------------------------------------------------------------



void __fastcall TForm1::FormCreate(TObject *Sender)
{
  Button1Click(Sender);
}
//---------------------------------------------------------------------------

void __fastcall TForm1::FormClose(TObject *Sender, TCloseAction &Action)
{
  DCAVIPlayer1->Active = false;
  DCAVIPlayer2->Active = false;
}
//---------------------------------------------------------------------------
void __fastcall TForm1::Edit1Change(TObject *Sender)
{
  try
  {
    DCAVIPlayer2->StartFrame = StrToInt(Edit1->Text);
  }
  catch (...)
  {
    DCAVIPlayer2->StartFrame = 0;
    Edit1->Text = "0";
  }
}
//---------------------------------------------------------------------------

void __fastcall TForm1::Edit2Change(TObject *Sender)
{
  try
  {
    DCAVIPlayer2->StopFrame = StrToInt(Edit2->Text);
  }
  catch (...)
  {
    DCAVIPlayer2->StopFrame = 28;
    Edit2->Text = "28";
  }
}
//---------------------------------------------------------------------------

 