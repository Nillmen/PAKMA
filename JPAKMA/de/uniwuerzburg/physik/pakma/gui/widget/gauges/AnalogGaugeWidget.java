package de.uniwuerzburg.physik.pakma.gui.widget.gauges;

import de.uniwuerzburg.physik.pakma.model.*;

import java.awt.BasicStroke;
import java.awt.Color;
import java.awt.Dimension;
import java.awt.Font;
import java.awt.Graphics;
import java.awt.Graphics2D;
import java.awt.RenderingHints;
import java.awt.Stroke;

/**
 *  Diese Klasse repr�sentiert ein analoges Anzeigeinstrument
 **/
public class AnalogGaugeWidget extends ScaledGaugeWidget {
    private double centerX;
    private double centerY;
    private Stroke ptrStroke = new BasicStroke( 5,
                                                BasicStroke.CAP_ROUND,
                                                BasicStroke.JOIN_ROUND );
    /**
     *  Konstruktor f�r ein AnalogAnzeige-Objekt
     *  @param min Minimum der Skala
     *  @param max Maximum der Skala
     *  @param tickSpacing Abstand zwischen zwei Skalenstrichen
     *  @param majorTicks Anzahl kleiner Striche, zwischen zwei hervorgehobenen
     *  @param text Skalenbeschriftung des Me�instruments
     **/
    public AnalogGaugeWidget( WidgetModel model,
                              double min, double max,
                              double tickSpacing,
                              int majorTicks,
                              String text ) {
        super( model, min, max, tickSpacing, majorTicks, text );
    }

    public AnalogGaugeWidget() {
        this( null, 0.0, 1.0, 0.1, 5, "" );
    }
    
    public Dimension getPreferredSize( int size ) {
        return new Dimension( 150, 100 );
    }

    /**
     * Zeichnet das Objekt neu
     * @param g Referenz auf den Grafikkontext
     **/
    public void paintComponent( Graphics g ) {
        super.paintComponent( g );
        // Skalenmittelpunkt updaten
        centerX = getWidth() / 2;
        centerY = getHeight() + getHeight() / 5;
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
        Graphics2D g2d = (Graphics2D)g;
        // Winkel zwischen zwei Skalenstrichen
        int steps = (int)((max-min)/tickSpacing);
        double step = (120/(max-min)) * tickSpacing;
        // Z�hler f�r gro�e Striche
        int tick = 0;
        int mx1, my1, mx2, my2;

        if ( step<=0 )
            return;

        // Den Ursprung des Graphikkontextes in die Skalenmitte verschieben
        g2d.translate( centerX, centerY );
        g2d.setColor( Color.black );

        // Skalenstrichen zeichnen
        for ( double i = 150; i >= 30; i -= step ) {
            // Anfangspunkte der Skalenstriche berechnen
            mx1 = (int)(Math.cos( Math.toRadians( i ) )*(centerX-5));
            my1 = -(int)(Math.sin( Math.toRadians( i ) )*(centerY-20));

            // Entscheiden, ob gro�er oder kleiner Teilstrich gezeichnet wird
            if ( (tick % majorTicks)==0 ) {
                // Gro�en Teilstrich zeichnen und beschriften
                mx2 = (int)(Math.cos( Math.toRadians( i ) )*(centerX-5)*0.95);
                my2 = -(int)(Math.sin( Math.toRadians( i ) )*(centerY-20)*0.95);

                // String f�r Skalenbeschriftung erzeugen
                String value = String.valueOf( min+(tick*tickSpacing) );
                // L�nge des Strings in Pixeln bestimmen
                double strLen = g2d.getFontMetrics().stringWidth( value );
                // Verschiebung um String zu zentrieren
                int sl2 = (int)(strLen/2);
                // Winkelabh�ngiger Faktor, um den String au�erhalb der Skala
                // zu halten
                int dx = (int)(Math.cos( Math.toRadians( i ) )*strLen)/2;
                // Koordinaten f�r Beschriftung berechnen
                int sx1 = (int)(Math.cos( Math.toRadians( i ) )*(centerX-5)*1.02)-sl2;
                int sy1 = -(int)(Math.sin( Math.toRadians( i ) )*(centerY-20)*1.02);
                // Und String zeichnen
                g2d.drawString( value, sx1+dx, sy1 );
            } else {
                // Kleinen Teilstrich zeichnen
                mx2 = (int)(Math.cos( Math.toRadians( i ) )*(centerX-5)*0.98);
                my2 = -(int)(Math.sin( Math.toRadians( i ) )*(centerY-20)*0.98);
            }
            // Und zeichnen
            g2d.drawLine( mx1, my1, mx2, my2 );
            // Teilstriche z�hlen
            tick++;
        }

        // Den Ursprung wieder zur�ckschieben
        g2d.translate( -centerX, -centerY );

        // Die Me�ger�tbezeichnung in fetter Schrift und zentriert drucken
        g2d.setFont( g2d.getFont().deriveFont( Font.BOLD ) );
        centerString( g, text, (int)(getHeight()*2.0/3) );
    }

    protected void drawPointer( Graphics g ) {
        // Me�wert holen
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

        double ratio = (120/(max-min)) * (w-min);
        Graphics2D g2d = (Graphics2D)g;

        g2d.setColor( getColor() );
        // Den Ursprung des Graphikkontextes in die Skalenmitte verschieben
        g2d.translate( centerX, centerY );

        // Endpunkt des d�nnen Zeigers berechnen
        int sx = (int)Math.round(Math.cos(Math.toRadians(150-ratio))*(centerX-5));
        int sy = -(int)Math.round(Math.sin(Math.toRadians(150-ratio))*(centerY-20));
        // Endpunkt des dicken Zeigers berechnen
        int sx1 = (int)Math.round(Math.cos(Math.toRadians(150-ratio))*(centerX-5)*0.9);
        int sy1 = -(int)Math.round(Math.sin(Math.toRadians(150-ratio))*(centerY-20)*0.9);

        // D�nnen Teil des Zeigers zeichnen
        g2d.drawLine( 0, 0, sx, sy );
        // Strichdicke setzen
        g2d.setStroke( ptrStroke );
        // Dicken Teil des Zeigers zeichnen
        g2d.drawLine( 0, 0, sx1, sy1 );
        // Den Ursprung wieder zur�ckschieben
        g2d.translate( 0, 0 );
    }
}

