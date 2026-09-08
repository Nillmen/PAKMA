package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.*;
import java.util.*;
import java.awt.geom.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.control.*;


/**
 *
 * @see Widget
 * @version $Revision: 1.3 $
 **/

public class ShearBorderModifier extends WidgetModifier {
    protected final static int HAND_RADIUS = 6;
    public final static int SPOT_LEFT = 1;
    public final static int SPOT_RIGHT = 2;
    
    public ShearBorderModifier( Widget widget ) {
        this( widget, Color.black );
    }

    public ShearBorderModifier( Widget widget, Color c ) {
        super( widget, c );
        setBounds( getX()-HAND_RADIUS, getY()-HAND_RADIUS,
                   getWidth()+2*HAND_RADIUS, getHeight()+2*HAND_RADIUS );
    }

    public ControlStrategy getControl() {
        return new ShearBorderControl();
    }
    
    public void paintComponent( Graphics g ) {
        super.paintComponent( g );
        if ( isAntiAliased ) {
            ((Graphics2D) g).setRenderingHint( RenderingHints.KEY_ANTIALIASING,
                                               RenderingHints.VALUE_ANTIALIAS_ON );
        }
        Point2D pt;
        pt = getHotPointLeft();
        g.setColor( Color.white );
        g.fillOval( (int) ( pt.getX() - HAND_RADIUS - getX() ),
        	    (int) ( pt.getY() - HAND_RADIUS - getY() ),
        	    2*HAND_RADIUS,
        	    2*HAND_RADIUS );
        g.setColor( color );
        g.drawOval( (int) ( pt.getX() - HAND_RADIUS - getX() ),
        	    (int) ( pt.getY() - HAND_RADIUS - getY() ),
        	    2*HAND_RADIUS,
        	    2*HAND_RADIUS );
        pt = getHotPointRight();
        g.setColor( Color.white );
        g.fillOval( (int) ( pt.getX() - HAND_RADIUS - getX() ),
        	    (int) ( pt.getY() - HAND_RADIUS - getY() ),
        	    2*HAND_RADIUS,
        	    2*HAND_RADIUS );
        g.setColor( color );
        g.drawOval( (int) ( pt.getX() - HAND_RADIUS - getX() ),
        	    (int) ( pt.getY() - HAND_RADIUS - getY() ),
        	    2*HAND_RADIUS,
        	    2*HAND_RADIUS );
    }

    protected void update( Observable o ) {
        WidgetModel model = widget.getModel();
        setBounds( model.getInt( WidgetModel.ATTR_X )-HAND_RADIUS,
                   model.getInt( WidgetModel.ATTR_Y )-HAND_RADIUS,
                   model.getInt( WidgetModel.ATTR_WIDTH )+2*HAND_RADIUS, 
                   model.getInt( WidgetModel.ATTR_HEIGHT )+2*HAND_RADIUS );
    }
    
    public Point getHotPointLeft() {
    	if ( model.contains( BorderWidget.POINT_O ) ) {
    		Point2D pt = model.getPoint( BorderWidget.POINT_O );
    		return new Point( (int) pt.getX(), (int) pt.getY() );
    	} else {
    		int x = model.getInt( WidgetModel.ATTR_X );
    		int y = model.getInt( WidgetModel.ATTR_Y );
    		return new Point( x, y );
    		}
    	}
    
    public Point getHotPointRight() {
    	if ( model.contains( BorderWidget.POINT_A ) ) {
    		Point2D pt = model.getPoint( BorderWidget.POINT_A );
    		return new Point( (int) pt.getX(), (int) pt.getY() );
    	} else {
    		int x = model.getInt( WidgetModel.ATTR_X ) + model.getInt( WidgetModel.ATTR_WIDTH );
    		int y = model.getInt( WidgetModel.ATTR_Y );
    		return new Point( x, y );
    		}
    	}
    
    /*
    public boolean isHotSpot( int x, int y ) {
    	Rectangle rect = new Rectangle( x-HAND_RADIUS, y-HAND_RADIUS, 2*HAND_RADIUS, 2*HAND_RADIUS );
    	return rect.contains( getHotPointLeft() );
	}
	*/

    public int getHotSpot( int x, int y ) {
    	Rectangle rect = new Rectangle( x-HAND_RADIUS, y-HAND_RADIUS, 2*HAND_RADIUS, 2*HAND_RADIUS );
    	if ( rect.contains( getHotPointLeft() ) ) return SPOT_LEFT;
    	if ( rect.contains( getHotPointRight() ) ) return SPOT_RIGHT;
    	return SPOT_NONE;
    	}

}
