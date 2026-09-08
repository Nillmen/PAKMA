package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.BasicStroke;
import java.awt.Color;
import java.awt.Dimension;
import java.awt.Graphics;
import java.awt.Graphics2D;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.dlg.*;


/**
 * @version $Revision: 1.18 $
 **/
public class PMAdoptWidget extends PMWidget {

    public PMAdoptWidget() {
        super();
        setOpaque( false );				
    }

    public PMAdoptWidget( WidgetModel model ) {
        super( model );
        setOpaque( false );	
    }

    public String getPreferredName () {
        return "Ad";
     }	

    public Dimension getPreferredSize( int size ) {
        switch ( size ) {
            case 1: return new Dimension( 36, 36 );
            case 2: return new Dimension( 54, 54 );
        }
        return new Dimension( 24, 24 );
    }


    public AbstractDialog getPropertyDialog () {
        return new PMAdoptDialog( 24, 24, 40, 40, 56, 56, getModel() );
    } 
    
    public void paintComponent( Graphics g ) {
//     super.paintComponent( g );
        Graphics2D g2d = (Graphics2D)g;
        int lineWidth = 2;
        BasicStroke stroke = new BasicStroke( lineWidth );
        g2d.setStroke( stroke );

        int x = (int)lineWidth/2;
        int width = getWidth()-lineWidth-1;
        int y = x;
        int height = width;

        double realWidth = (double)getWidth();
				
        g2d.setColor( Color.white );
        g2d.fillRect( x, y, width, height );
        g2d.setColor( color );
        g2d.drawRect( x, y, width, height );				
        g2d.drawLine( (int)(0.2*realWidth), getHeight()/2,
                      (int)(0.40*realWidth), getHeight()/2 );
        g2d.drawLine( (int)(0.40*realWidth), getHeight()/2,
                      (int)(0.55*realWidth), (int)(0.25*realWidth) );
        g2d.drawLine( (int)(0.65*realWidth), getHeight()/2,
                      (int)(0.8*realWidth), getHeight()/2 );
        g2d.fillOval( (int)(0.645*realWidth),
                      getHeight()/2-(int)(0.05*realWidth),
                      (int)(0.1*realWidth),
                      (int)(0.1*realWidth) );
    }
}
