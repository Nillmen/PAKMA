package de.uniwuerzburg.physik.pakma.util;

import java.awt.*;
import javax.swing.*;
import java.awt.print.*;


public class PrintUtilities implements Printable {
    private Component comp;
    private boolean countPages;
    private int pageCount;

    public PrintUtilities( Component comp ) {
        this.comp = comp;
    }

    public static void printComponent( Component comp ) {
        new PrintUtilities( comp ).print();
    }

    public void print() {
        PrinterJob printJob = PrinterJob.getPrinterJob();
        printJob.setPrintable( this );
        if ( printJob.printDialog() )
            try {
                countPages = true;
                printJob.print();
            } catch( PrinterException pe ) {
                EventLog.out.put( EventLog.ERROR, this,
                                  "Error printing: "+pe );
            }
    }

    public int print( Graphics g, PageFormat pageFormat, int pageIndex ) {
        // beim ersten Aufruf wissen wir noch nicht wieviele Seiten es geben
        // wird, aber eine ist es bestimmt ;-)
        if ( countPages==true )
            pageCount = 1;

        if ( pageIndex>=pageCount )
            return NO_SUCH_PAGE;
        else {
            Graphics2D g2d = (Graphics2D)g;
            // Zeichenbereich so verschieben, da� die gew�hlte Seite
            // gezeichnet wird
            g2d.translate( pageFormat.getImageableX(),
                           pageFormat.getImageableY()
                           -pageIndex*pageFormat.getImageableHeight() );
            // Die Geschwindigkeit und Qualit�t des Ausdrucks leiden
            // dramatisch, wenn einer der Container Double-Buffering
            // aktiviert hat. Daher global ausschalten
            setDoubleBuffering( comp, false );
            // Breite von Componente und Druckbereich anpassen, das
            // funktioniert beim Ausdruck einer JEditorPane wunderbar
            int w = comp.getWidth();
            comp.setSize( (int)pageFormat.getImageableWidth(),
                          comp.getHeight() );
            // beim ersten Aufruf die Zahl der Seiten bestimmen
            if ( countPages ) {
                pageCount = (int)comp.getHeight()
                    /(int)pageFormat.getImageableHeight();
                if ( (int)comp.getHeight()
                    %(int)pageFormat.getImageableHeight() != 0 )
                    pageCount += 1;
                countPages = false;
            }
            // pinseln bitte!
            comp.paint( g2d );
            // und die Breite wieder zur�cksetzen
            comp.setSize( w, comp.getHeight() );
            // Double-Buffering wieder zulassen
            setDoubleBuffering( comp, true );

            return PAGE_EXISTS;
        }
    }

    protected static void setDoubleBuffering( Component comp, boolean b ) {
        RepaintManager currentManager = RepaintManager.currentManager( comp );
        currentManager.setDoubleBufferingEnabled( b );
    }
}

