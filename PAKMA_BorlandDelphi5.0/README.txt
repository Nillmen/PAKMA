================================================================================
                    HUONG DAN BIEN DICH VA CHAY PROJECT PAKMA 2002
                              (Ho tro Borland Delphi 7)
================================================================================

1. GIOI THIEU:
   - Day la ma nguon du an PAKMA 2002 (nguyen goc viet tren Borland Delphi 5.0).
   - Toan bo project da duoc refactor va cau hinh lai de tuong thich hoan toan
     voi trinh bien dich Borland Delphi 7 (32-bit).
   - Tat ca duong dan trong project deu duoc thiet lap duoi dang TUONG DOI (Relative Path).
     Nguoi dung co the sao chep / giai nen thu muc nay sang bat ky o dia (C:, D:, E:...)
     hoac may tinh khac ma van build va chay binh thuong.

================================================================================
2. CAU TRUC CAC FILE VA THU MUC CHINH:
   - build_and_run.bat : File kich ban tu dong tim Delphi 7 tren may, bien dich sach
                         toan bo ma nguon va khoi dong PAKMA.
   - Chay_PAKMA.bat    : Kich ban khoi chay nhanh Sources\Pakma.exe (duong dan tuong doi).
   - PAKMA 2002.lnk    : Shortcut khoi chay nhanh tren Windows.
   - Sources\          : Thu muc chua toan bo ma nguon project:
       + Pakma.dpr          : File project chinh cua chuong trinh.
       + Pakma.cfg, .dof    : File cau hinh bien dich (da nap san Search Path cua AddOns).
       + PakCassy\          : Du an con tao PakCassy.dll.
       + AddOns\            : Cac thu vien bo tro (CPort, FastTimer, Video dcAVI, lzrw...).
       + *.dll, *.ini, *.spr: Cac file thu vien dong, cau hinh va ngon ngu bat buoc
                              de Pakma.exe hoat dong.

================================================================================
3. HUONG DAN SU DUNG:

--- CACH 1: Khoi chay nhanh chuong trinh (1-Click) ---
   - Nhap dup chuot vao file "Chay_PAKMA.bat" (hoac shortcut "PAKMA 2002.lnk").
   - Kich ban se tu dong chuyen vao thu muc Sources va khoi dong Pakma.exe.

--- CACH 2: Tu dong build va chay bang script (Khuyen nghi) ---
   - Nhap dup chuot vao file "build_and_run.bat".
   - Script se tu dong:
       1. Do tim trinh bien dich dcc32.exe cua Delphi 7 (trong Registry, cac thu
          muc cai dat pho bien hoac bien moi truong PATH).
       2. Bien dich sach module "PakCassy\PakCassy.dpr" -> tao "PakCassy.dll".
       3. Bien dich sach "Pakma.dpr" -> tao "Pakma.exe".
       4. Tu dong khoi chay PAKMA.

--- CACH 3: Mo va bien dich bang giao dien Delphi 7 IDE (GUI) ---
   - Buoc 1: Khoi dong phan mem Borland Delphi 7 tren may.
   - Buoc 2: Chon menu File -> Open Project... (hoac Ctrl + F11).
   - Buoc 3: Mo file: Sources\Pakma.dpr
   - Buoc 4: Chon menu Project -> Build Pakma (hoac nhan Shift + F9).
             *Luu y: Chon "Build" thay vi chi "Compile" de Delphi 7 bien dich lai
              toan bo cac file .dcu cu cua Delphi 5.
   - Buoc 5: Nhan F9 (hoac nut Run mau xanh) de chay chuong trinh.

================================================================================
4. LUU Y QUAN TRONG DANG CHO NGUOI PHAT TRIEN:
   - Search Path: Project su dung cac thu vien trong thu muc AddOns. Duong dan Search Path
     da duoc khai bao tuong doi trong Pakma.dof:
       AddOns\Video\Units;AddOns\CPort\Sources;AddOns\FastTimer;AddOns\CASSY;AddOns\lzrw
   - Khong can cai dat them component VCL ngoai vao bang Palette cua Delphi 7 vi tat ca
     cac thu vien deu duoc goi thong qua ma nguon code (.pas).
   - File thuc thi (Pakma.exe) va cac file DLL (pakmess.dll, pakmath.dll, PakCassy.dll)
     cung cac file ngon ngu (deutsch.spr, english.spr), file cau hinh (PAKMA.INI)
     nam tap trung trong thu muc "Sources\" de dam bao tinh dong goi va toan ven.
