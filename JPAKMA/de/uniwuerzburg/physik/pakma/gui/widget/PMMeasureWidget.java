package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.BasicStroke;
import java.awt.Color;
import java.awt.Dimension;
import java.awt.Graphics;
import java.awt.Graphics2D;
import java.awt.geom.Point2D;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.dlg.*;

/**
 * @version $Revision: 1.14 $
 **/
public class PMMeasureWidget extends PMWidget {
    public PMMeasureWidget() {
        super();
        setOpaque( false );				
    }

    public PMMeasureWidget( WidgetModel model ) {
        super( model );
        setOpaque( false );	
    }

    public String getPreferredName () {
    	return "M";
    }
    
    public Dimension getPreferredSize( int size ) {
        switch ( size ) {
            case 1: return new Dimension( 36, 36 );
            case 2: return new Dimension( 54, 54 );
        }
        return new Dimension( 24, 24 );
    }

    public AbstractDialog getPropertyDialog () {
        return new PMMeasureDialog( 24, 24, 40, 40, 56, 56, getModel() );
    } 

    public void paintComponent( Graphics g ) {
//        super.paintComponent( g );
        Graphics2D g2d = (Graphics2D)g;
        int lineWidth = 2;
        BasicStroke stroke = new BasicStroke( lineWidth );
        g2d.setStroke( stroke );

        int x = (int) lineWidth/2;
        int width = getWidth()-lineWidth-1;
        int y = x;
        int height = width;

        double realWidth = (double) getWidth ();

        g2d.setColor( Color.white );
        g2d.fillRect( x, y, width, height );
        g2d.setColor( color );
        //g2d.setColor( Color.red );
        g2d.drawRect( x, y, width, height );
        g2d.drawLine( (int)(0.25*realWidth),
                      (int)(0.25*realWidth),
                      (int)(0.7*realWidth),
                      (int)(0.25*realWidth) );
        g2d.drawOval( (int)(0.5*realWidth),
                      (int)(0.25*realWidth),
                      (int)(0.3*realWidth),
                      (int)(0.3*realWidth) );
//          g2d.setFont( new java.awt.Font( "dialog", 1, 
//                                          (int)(8.0*java.lang.Math.pow( 1.5, (double)size))) );
        g2d.drawString( "mess",
                        lineWidth+lineWidth/2,
                        getHeight()-lineWidth*2 );
    }

    protected void createTerminals() {
        if ( model.get( "out0" )==null )
            model.put( "out0", new Point2D.Double( 1.0, 0.5 ) );
    }
}
