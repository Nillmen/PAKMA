package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.*;
import java.util.*;
import java.awt.geom.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.control.*;

/**
 * Modifier f�r das PinWidget
 *
 * @version $Revision: 1.14 $
 **/

public class PinWidgetModifier extends WidgetModifier {
    public final static int SPOT_DRAGLINE = 20;
    public final static Color PIN_COLOR = new Color( 255, 64, 24 );
    public final static Color LAZY_COLOR = Color.red;
    public final static Color BUSY_COLOR = Color.green;
    private boolean isTargeted = false;
    private boolean rubberActive = false;
    private boolean isRigid;
    private Point rubberPt = new Point();  // Absolutkoordinaten
    private Rectangle fullBounds = new Rectangle( widget.getBounds() );

    public PinWidgetModifier( Widget widget ) {
        this( widget, Color.black );
    }

    public PinWidgetModifier( Widget widget, Color c ) {
        super( widget, c );
    }

    public void setDesignMode( boolean design ) {
        super.setDesignMode( design );
        setVisible( design );
    }

    public void paintComponent( Graphics g ) {
        if ( isAntiAliased ) {
            ((Graphics2D)g).setRenderingHint( RenderingHints.KEY_ANTIALIASING,
                                              RenderingHints.VALUE_ANTIALIAS_ON );
        }
        int dia = PinWidget.PIN_DIAMETER;
        int x = model.getInt( WidgetModel.ATTR_X ) - (int) getX();
        int y = model.getInt( WidgetModel.ATTR_Y ) - (int) getY();
        //B�ppel malen:
        g.setColor( PIN_COLOR );
        g.fillOval( x - dia / 2, y - dia / 2, dia - 1, dia - 1 );
        g.setColor( model.getColor( WidgetModel.ATTR_COLOR ) );
        g.drawOval( x - dia / 2, y - dia / 2, dia - 1, dia - 1 );
        g.fillOval( x - dia / 2 + dia / 3, y - dia / 2 + dia / 3, dia / 3, dia / 3 );
        //Bestehende Verbindungen malen:
        Point2D pt;
        g.setColor( model.getColor( WidgetModel.ATTR_COLOR ) );
        for ( int i=0; i<model.getInt( PinWidget.ATTR_TARGET_COUNT ); i++ ) {
            pt = getTargetPoint( i );
            if ( pt != null )
                g.drawLine( x, y,
                            (int)(pt.getX() - getX()),
                            (int)(pt.getY() - getY()) );
        }
        //Gummiband malen:
        if ( rubberActive ) {
            g.setColor( isTargeted?BUSY_COLOR:LAZY_COLOR );
            g.drawLine( x, y,
                        rubberPt.x - (int)getX(), rubberPt.y - (int)getY() );
        }
    }

    public int getHotSpot( int x, int y ) {
        if ( widget.getBounds().contains( x, y ) ) {
            Point p = getCenterPoint( getModel() );
            if ( 6*p.distance( x, y )<PinWidget.PIN_DIAMETER )
                return SPOT_DRAGLINE;
            else
                return SPOT_CENTER;
        } else
            return SPOT_NONE;
    }

    public ControlStrategy getControl() {
        return new PinWidgetControl();
    }

    public void update( Observable o ) {
        super.update( o );
        isRigid = (model.getInt( PinWidget.ATTR_RIGID_CONNECTION )==1);
        setBounds( getFullBounds() );
    }

    public void setRubberPoint( Point pt ) {
        rubberPt.setLocation( pt );
        Rectangle rect = new Rectangle( fullBounds );
        rect.add( rubberPt );
        setBounds( rect );
    }

    protected Point2D getTargetPoint( int nr ) {
        if ( nr >= model.getInt( PinWidget.ATTR_TARGET_COUNT ) )
            return null;
        String s = PinWidget.ATTR_TARGET_NAME + nr;
        WidgetModel targetModel;
        String targetKey;
        Point2D pt;
        targetModel = (WidgetModel)getDocument().get( model.getString( s ) );
        if ( targetModel==null )
            return null;
        targetKey = model.getString( PinWidget.ATTR_TARGET_POINT + nr );
        if ( targetKey.equals( AnimWidgetBase.TARGET_CENTER ) )
            pt = getCenterPoint( targetModel );
        else
            pt = targetModel.getPoint( targetKey );
        return pt;
    }

    protected Point getCenterPoint( WidgetModel m ) {
        int x = m.getInt( WidgetModel.ATTR_X )
                  + m.getInt( WidgetModel.ATTR_WIDTH ) / 2;
        int y = m.getInt( WidgetModel.ATTR_Y )
                  + m.getInt( WidgetModel.ATTR_HEIGHT ) / 2;
        return new Point( x, y );
    }

    public void setRubberActive( boolean b ) {
        rubberActive = b;
    }

    public boolean isRubberActive() {
        return rubberActive;
    }
    
    public void setTargeted( boolean b ) {
        isTargeted = b;
    }

    public boolean getTargeted() {
        return isTargeted;
    }

    /**
     * Ermittelt die Groesse inklusive aller festen Verbindungen (ohne
     * rubberband).
     **/
    public void updateFullBounds() {
        int x = model.getInt( WidgetModel.ATTR_X );
        int y = model.getInt( WidgetModel.ATTR_Y );
        int dia = PinWidget.PIN_DIAMETER;
        int dx = 0;
        int dy = 0;
        if ( !isRigid ) {
            fullBounds.x = x - dia / 2;
            fullBounds.y = y - dia / 2;
            fullBounds.width = dia;
            fullBounds.height = dia;
        } else {
            fullBounds = widget.getBounds();
            dx = x - dia / 2 - fullBounds.x;
            dy = y - dia / 2 - fullBounds.y;
        }
        Point2D pt;
        for ( int i=0; i<model.getInt( PinWidget.ATTR_TARGET_COUNT ); i++ ) {
            pt = getTargetPoint( i );
            if ( pt != null )
                fullBounds.add( pt );
        }
        fullBounds.x = fullBounds.x + dx;
        fullBounds.y = fullBounds.y + dy;
    }

    public Rectangle getFullBounds() {
        updateFullBounds();
        return fullBounds;
    }

    public Rectangle getWidgetBounds() {
        return widget.getBounds();
    }
}
