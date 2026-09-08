package de.uniwuerzburg.physik.pakma.gui.widget;


import java.awt.BasicStroke;
import java.awt.Color;
import java.awt.Dimension;
import java.awt.Graphics;
import java.awt.Graphics2D;
import java.awt.Polygon;
import java.awt.geom.Point2D;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.dlg.*;


/**
 * @version $Revision: 1.14 $
 **/
public class PMSteerWidget extends PMWidget {

    public PMSteerWidget() {
        super();
        setOpaque( false );				
    }

    public PMSteerWidget( WidgetModel model ) {
        super( model );
        setOpaque( false );	
    }

    public String getPreferredName () {
    	return "St";
    }

    public Dimension getPreferredSize( int size ) {
        switch ( size ) {
            case 1: return new Dimension( 36, 36 );
            case 2: return new Dimension( 54, 54 );
        }
        return new Dimension( 24, 24 );
    }

    public AbstractDialog getPropertyDialog () {
        return new PMSteerDialog( 36, 24, 60, 40, 84, 56, getModel() );
    } 
    
    public void paintComponent( Graphics g ) {
//          super.paintComponent( g );
        Graphics2D g2d = (Graphics2D)g;
        int lineWidth = 2;
        BasicStroke stroke = new BasicStroke( lineWidth );
        g2d.setStroke( stroke );

        int x = (int) lineWidth/2;
        int width = getWidth()-lineWidth-1;
        int y = x;
        int height = width;

        double realWidth = (double)getWidth();
        Polygon steuerStick;
        steuerStick = new Polygon( new int[]{ (int)(0.25*realWidth),
                                              (int)(0.75*realWidth),
                                              (int)(0.65*realWidth),
                                              (int)(0.35*realWidth) }, 
                                   new int[]{ (int)(0.7*realWidth),
                                              (int)(0.7*realWidth),
                                              (int)(0.5*realWidth),
                                              (int) (0.5*realWidth) },
                                   4 );
				
        g2d.setColor( Color.white );
        g2d.fillRect( x, y, width, height );
        g2d.setColor( color );
        g2d.drawRect( x, y, width, height );
        g2d.drawPolygon( steuerStick );
        g2d.drawLine( getWidth()/2,
                      (int)(0.55*realWidth),
                      getWidth()/2,
                      (int)(0.25*realWidth) );
        g2d.fillOval( (int)(0.45*realWidth),
                      (int)(0.25*realWidth),
                      (int)(0.1*realWidth),
                      (int)(0.1*realWidth) );
    }

    protected void createTerminals() {
        if ( model.get( INPUT_PREFIX+"0" )==null )
            model.put( INPUT_PREFIX+"0", new Point2D.Double( 0.0, 0.5 ) );
    }
}
