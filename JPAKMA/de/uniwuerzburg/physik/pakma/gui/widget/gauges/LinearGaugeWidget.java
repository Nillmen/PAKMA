package de.uniwuerzburg.physik.pakma.gui.widget.gauges;

import java.awt.BasicStroke;
import java.awt.Color;
import java.awt.Dimension;
import java.awt.Font;
import java.awt.Graphics;
import java.awt.Graphics2D;
import java.awt.RenderingHints;
import java.awt.Stroke;

import de.uniwuerzburg.physik.pakma.model.*;

/**
 *  Diese Klasse repr�sentiert eine analoge Bandanzeige
 **/
public class LinearGaugeWidget extends ScaledGaugeWidget {
    private int rand = 20;
    private Stroke ptrStroke = new BasicStroke( 3,
                                                BasicStroke.CAP_ROUND,
                                                BasicStroke.JOIN_ROUND );

    /**
     *  Konstruktor f�r ein BandAnzeige-Objekt
     *  @param min Minimum der Skala
     *  @param max Maximum der Skala
     *  @param TickSpacing Abstand zwischen zwei Skalenstrichen
     *  @param majorTicks Anzahl kleiner Striche zwischen zwei hervorgehobenen
     *  @param text Skalenbeschriftung des Me�instruments
     **/
    public LinearGaugeWidget( WidgetModel model,
                              double min, double max,
                              double tickSpacing,
                              int majorTicks,
                              String text ) {
        super( model, min, max, tickSpacing, majorTicks, text );
        // Defaultfarben setzen
        setBackground( Color.white );
        setForeground( Color.black );
    }

    public LinearGaugeWidget() {
        this( null, 0.0, 1.0, 0.1, 5, "" );
    }
    
    public Dimension getPreferredSize( int size ) {
        return new Dimension( 150, 50 );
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
        // Anzahl der Pixel zwischen zwei Skalenstrichen
        int height = getHeight();
        int width = getWidth();
        double step = (width-(2*rand)) / ((max-min) / tickSpacing);
        double w = width-rand+1;
        // Z�hler f�r gro�e Striche
        int tick = 0;

        // dieser Check ist eigentlich Bullshit, aber wenn der Rest der
        // Methode nicht ge�ndert werden soll, braucht man ihn um eine
        // Endlosschleife zu verhindern. Eigentlich geh�rt der Rest ge�ndert!
        if ( step==0 || width<=2*rand || w<=0 )
            return;

        // Skalenstriche zeichnen
        for ( double i = rand; i <= w; i += step ) {
            // Entscheiden, ob gro�er oder kleiner Teilstrich gezeichnet
            // werden soll
            if ( tick % majorTicks == 0 ) {
                // Gro�en Teilstrich zeichnen und beschriften
                g.drawLine( (int)i, height/5, (int)i, height* 4/5 );
                // Beschriftung erzeugen
                String value = String.valueOf( min+(tick*tickSpacing) );
                // und relativ zum dazugeh�rigen Skalenstrich zentriert
                // schreiben
                g.drawString( value,
                              (int)(i-(g.getFontMetrics().stringWidth(value)/2)),
                              height/5-2 );
            } else {
                // Kleinen TeilStrich zeichnen
                g.drawLine( (int)i, height/5, (int)i, height* 3/5 );
            }
            tick++;
        }

        // Die Me�ger�tbezeichnung in fetter Schrift und zentriert drucken
        g.setFont( g.getFont().deriveFont( Font.BOLD ) );
        centerString( g, text,
                      (int)(height-(g.getFontMetrics().getDescent())) );
    }

    protected void drawPointer( Graphics g ) {
        g.setColor( getColor() );
        // Wert holen
        double w = getValue();
        // Me�wert Over- oder Underflow?
        if ( w > max || w < min ) {
            // Me�wert auf den jeweiligen Anschlag setzen
            String err;
            if ( w>max ) {
                err = LT( "Overflow" );
                w = max;
            } else {
                err = LT( "Underflow" );
                w = min;
            }
            centerString( g, err, (int)(getHeight()-20) );
        }

        // Zeigerposition aus Me�wert und Panelgr��e berechnen
        double wPos = ((double)getWidth()-40)/(max-min) * (w-min) + 20;
        // Zeiger zeichnen
        ((Graphics2D)g).setStroke( ptrStroke );
        g.drawLine( (int)wPos, getHeight()/5, (int)wPos, getHeight() * 4/5 );
    }
}

