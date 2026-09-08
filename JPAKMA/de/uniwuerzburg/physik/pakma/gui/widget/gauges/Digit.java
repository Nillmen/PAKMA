package de.uniwuerzburg.physik.pakma.gui.widget.gauges;

import java.awt.*;
import javax.swing.*;

/**
 * Diese Klasse repr�sentiert eine einzelne 7-Segment Anzeige
 **/
public class Digit extends JComponent {
    // H�he des Digits
    private int height;
    // Breite des Digits
    private int width;
    private char value;
    private boolean decimalPointSet;

    // Randbreite, wird nicht zum zeichnen genutzt
    private int frameThickness = 5;
    // H�he eines horizontalen Balkens
    private int horHeight;
    // Breite eines horizontalen Balkens
    private int horWidth;
    // Abstand eines horizontalen Balkens vom linken bzw. rechten Rand
    private int horDist;
    // H�he eines vertikalen Balkens
    private int vertHeight;
    // Breite eines vertikalen Balkens
    private int vertWidth;
    // Abstand eines vertikalen Balkens vom oberen bzw. unteren Rand
    private int vertDist;

    /**
     *  Konstruktor f�r ein Digit-Objekt
     *  @param value darzustellendes Zeichen; m�glich sind 0-9, e, - und Blank
     *  @param decimalPointSet Flag, das anzeigt, ob der Dezimalpunkt sichtbar
     *  sein soll
     **/
    public Digit( char value, boolean decimalPointSet ) {
        this.decimalPointSet = decimalPointSet;
        setForeground( Color.red );
        setOpaque( false );
        setValue( value );
    }

    /**
     * Setzt neuen darzustellenden Character
     * @param value Neuer Character
     **/
    public void setValue( char value ) {
        this.value = value;
        repaint( 10 );
    }

    /**
     * Setzt Dezimalpunkteigenschaft
     * @param decimalPointSet Flag, ob Dezimalpunklt sichtbar ist
     **/
    public void setDecimalPoint( boolean decimalPointSet ) {
        this.decimalPointSet = decimalPointSet;
        repaint();
    }

    /**
     * Zeichnet das Objekt neu
     * @param g Referenz auf den Grafikkontext
     **/
    public void paintComponent( Graphics g ) {
        super.paintComponent( g );

        // Die Ma�e des Digits bestimmen
        this.width = (int)(((double)getWidth()-2*(double)frameThickness)*0.7);
        this.height = getHeight()-2*frameThickness;

        // Die Ma�e der Balken bestimmen
        this.horHeight = (int)((double)height/9.5);
        this.horDist =  (int)((double)vertWidth*1.3);
        this.horWidth = (int)((double)width-2*horDist);
        this.vertHeight = (int)((double)height/2.375);
        this.vertWidth = (int)((double)width/5.5);
        this.vertDist = (int)((double)(horHeight)/2);

        g.setColor( getForeground() );

        if ( decimalPointSet ) {
            g.fillOval( width+((getWidth()-width-horHeight)/2),
                        height-horHeight+frameThickness,
                        horHeight, horHeight );
        }

        // Rahmen beachten
        g.translate( frameThickness, frameThickness );

        // Darstellbare Character(0-9,-,E) aus einzelnen Balken erstellen
        switch ( value ) {
        case '1':
            drawSeg3( g ); drawSeg6( g );
            break;
        case '2':
            drawSeg1( g ); drawSeg3( g ); drawSeg4( g );
            drawSeg5( g ); drawSeg7( g );
            break;
        case '3':
            drawSeg1( g ); drawSeg3( g ); drawSeg4( g );
            drawSeg6( g ); drawSeg7( g );
            break;
        case '4':
            drawSeg2( g ); drawSeg3( g ); drawSeg4( g );
            drawSeg6( g );
            break;
        case '5':
            drawSeg1( g ); drawSeg2( g ); drawSeg4( g );
            drawSeg6( g ); drawSeg7( g );
            break;
        case '6':
            drawSeg1( g ); drawSeg2( g ); drawSeg5( g );
            drawSeg7( g ); drawSeg6( g ); drawSeg4( g );
            break;
        case '7':
            drawSeg1( g ); drawSeg3( g ); drawSeg6( g );
            break;
        case '8':
            drawSeg1( g ); drawSeg2( g ); drawSeg3( g );
            drawSeg4( g ); drawSeg5( g ); drawSeg6( g ); drawSeg7( g );
            break;
        case '9':
            drawSeg4( g ); drawSeg2( g ); drawSeg1( g );
            drawSeg3( g ); drawSeg6( g ); drawSeg7( g );
            break;
        case '0':
            drawSeg1( g ); drawSeg2( g ); drawSeg5( g );
            drawSeg7( g ); drawSeg6( g ); drawSeg3( g );
            break;
        case ' ':
            break;
        case '-':
            drawSeg4( g );
            break;
        case 'r':
            drawSeg4( g ); drawSeg5( g );
            break;
        case 'e':
        case 'E':
            drawSeg1( g ); drawSeg2( g ); drawSeg4( g );
            drawSeg5( g ); drawSeg7( g );
            break;
        }
        // Nullpunkt zur�cksetzen
        g.translate( -frameThickness, -frameThickness );
    }

    // Segmentnummerierung:
    //    11111
    //  2       3
    //  2       3
    //  2       3
    //    44444
    //  5       6
    //  5       6
    //  5       6
    //    77777

    // Die einzelnen Balken zeichnen
    private void drawSeg1( Graphics g ) {
        g.fillRect( horDist, 0, horWidth, horHeight );
    }

    private void drawSeg2( Graphics g ) {
        g.fillRect( 0, vertDist, vertWidth, vertHeight );
    }

    private void drawSeg3( Graphics g ) {
        g.fillRect( width-vertWidth, vertDist, vertWidth, vertHeight );
    }

    private void drawSeg4( Graphics g ) {
        g.fillRect( horDist, (height-horHeight)/2, horWidth, horHeight );
    }

    private void drawSeg5( Graphics g ) {
        g.fillRect( 0, height-vertDist-vertHeight, vertWidth, vertHeight );
    }

    private void drawSeg6( Graphics g ) {
        g.fillRect( width-vertWidth, height-vertDist-vertHeight,
                    vertWidth, vertHeight );
    }

    private void drawSeg7( Graphics g ) {
        g.fillRect( horDist, height-horHeight, horWidth, horHeight );
    }
}
