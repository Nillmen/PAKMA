package de.uniwuerzburg.physik.pakma.gui.widget.gauges;

import java.awt.BasicStroke;
import java.awt.Color;
import java.awt.Dimension;
import java.awt.Font;
import java.awt.Graphics;
import java.awt.Graphics2D;
import java.awt.RenderingHints;

import de.uniwuerzburg.physik.pakma.model.*;

/**
 *  Diese Klasse repr�sentiert eine Thermometeranzeige
 */
public class ThermometerWidget extends ScaledGaugeWidget {
    /**
     *  Konstruktor f�r ein ThermoAnzeige-Objekt
     *  @param min Minimum der Skala
     *  @param max Maximum der Skala
     *  @param TickSpacing Abstand zwischen zwei Skalenstrichen
     *  @param majorTicks Anzahl kleiner Striche zwischen zwei hervorgehobenen
     *  @param text Skalenbeschriftung des Me�instruments
     **/
    public ThermometerWidget( WidgetModel model,
                              double min, double max,
                              double tickSpacing,
                              int majorTicks,
                              String text ) {
        super( model, min, max, tickSpacing, majorTicks, text );
        setBackground( Color.white );
        setForeground( Color.black );
    }

    public ThermometerWidget() {
        this( null, 0.0, 1.0, 0.1, 5, "" );
    }
    
    public Dimension getPreferredSize( int size ) {
        return new Dimension( 70, 120 );
    }

    /**
     * Zeichnet das Objekt neu
     * @param g Referenz auf den Grafikkontext
     **/
    public void paintComponent( Graphics g ) {
        super.paintComponent( g );

        // Antialiasing anwenden
        if ( isAntiAliased ) {
            ((Graphics2D)g).setRenderingHint( RenderingHints.KEY_ANTIALIASING,
                                              RenderingHints.VALUE_ANTIALIAS_ON );
        }
        // Skala zeichnen
        drawScale( g );
        // Zeiger zeichnen
        drawPointer( g );
    }

    private void drawScale( Graphics g ) {
        int steps = (int)((max-min) / tickSpacing);
        double step = ((double)getHeight()-55)/(max-min) * tickSpacing;
        double pos = getHeight()-35;
        int width = getWidth();
        int height = getHeight();

        if ( step<=0 )
            return;

        g.setColor( Color.black );

        // Skalenstrichen zeichnen
        for ( int n=0; n<=steps; n++ ) {
            // Entscheiden, ob gro�er oder kleiner Teilstrich gezeichnet wird
            if ( (n % majorTicks)==0 ) {
                // Gro�en Teilstrich zeichnen und beschriften
                g.drawLine( width/2-6, (int)pos, width/2+5, (int)pos );

                // Beschriftung erzeugen
                String value = String.valueOf( min + n*tickSpacing );
                // und relativ zum dazugeh�rigen Skalenstrich zentriert
                // schreiben
                g.drawString( value, width/2+10, (int)pos+5 );
            } else {
                // Kleinen Teilstrich zeichnen
                g.drawLine( width/2-3, (int)pos, width/2+2, (int)pos );
            }
            pos -= step;
        }

        // Die Me�ger�tbezeichnung in fetter Schrift und zentriert drucken
        g.setFont( g.getFont().deriveFont( Font.BOLD ) );
        centerString( g, text,
                      getHeight()-(g.getFontMetrics().getDescent()) );
    }

    protected void drawPointer( Graphics g ) {
        // Strichst�rke f�r "Quecksilberfaden"
        BasicStroke stroke = new BasicStroke( 2, BasicStroke.CAP_BUTT,
                                              BasicStroke.JOIN_MITER );
        g.setColor( getColor() );

        // Wert holen
        double w = getValue();
        if ( w < min ) w = min;
        // Zeigerposition aus Me�wert und Panelgr��e berechnen
        double wPos = getHeight()-35
            - ((double)getHeight()-55)/(max-min)*(w-min);

        // Kreis als "Quecksilberreservoir"
        g.fillArc( getWidth()/2-7, getHeight()-30, 14, 14, 0, 360 );
        // Strichst�rke setzen
        ((Graphics2D)g).setStroke( stroke );
        // "Quecksilberfaden" zeichnen
        g.drawLine( getWidth()/2, getHeight()-25,
                    getWidth()/2, (int)wPos );
    }
}

