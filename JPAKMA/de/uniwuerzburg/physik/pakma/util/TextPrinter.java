package de.uniwuerzburg.physik.pakma.util;

import java.awt.*;
import java.awt.print.*;


public class TextPrinter implements Printable {
    protected LineReader rd;
    protected String nextLine;

    public TextPrinter( LineReader rd ) {
        this.rd = rd;
    }

    public static void print( LineReader rd ) {
        new TextPrinter( rd ).print();
    }

    public void print() {
        PrinterJob job = PrinterJob.getPrinterJob();
        job.setPrintable( this );
        if ( job.printDialog() )
            try {
                job.print();
            } catch( PrinterException pe ) {
                EventLog.out.put( EventLog.EXCEPTION, this, 
                                  "Error printing: " + pe );
            }
    }

    public int print( Graphics g, PageFormat pageFormat, int pageIndex ) {
        Graphics2D g2d = (Graphics2D)g;
        g2d.translate( pageFormat.getImageableX(),
                       pageFormat.getImageableY() );
        return printPage( g2d, pageFormat, pageIndex );
    }

    protected int printPage( Graphics g, PageFormat pageFormat, 
                             int pageIndex ) {
        String line;
        int linesForThisPage = 0;
        double pageHeight = pageFormat.getHeight();
        Font font = new Font( "Monospaced", Font.PLAIN, 12 );

        g.setColor( Color.black );
        g.setFont( font );        
        FontMetrics fm = g.getFontMetrics( font );
        int fontHeight = fm.getHeight();
        int fontDescent = fm.getDescent();
        int curHeight = 0;

        try {
            while ( true ) {
                if ( nextLine==null )
                    line = rd.readLine();
                else {
                    line = nextLine;
                    nextLine = null;
                }

                if ( line==null )
                    break;
                else {
                    if ((curHeight + fontHeight) > pageHeight) {
                        // der Text mu� auf die n�chste Seite
                        nextLine = line;
                        break;
                    }
                    curHeight += fontHeight;
                    g.drawString( line, 0, curHeight - fontDescent );
                    linesForThisPage++;
                }
            }
        } catch ( Exception e ) {
            EventLog.out.put( EventLog.EXCEPTION, this, 
                              "Printer exception: " + e );
        }

        return linesForThisPage>0?PAGE_EXISTS:NO_SUCH_PAGE;
    }
}
