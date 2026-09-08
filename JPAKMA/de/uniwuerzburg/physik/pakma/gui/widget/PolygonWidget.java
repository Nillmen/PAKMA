package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.*;
import java.awt.geom.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.control.*;
import de.uniwuerzburg.physik.pakma.gui.action.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;
import de.uniwuerzburg.physik.pakma.gui.dlg.*;

/**
 *
 * PolygonWidget
 *
 **/

public class PolygonWidget extends TransformWidgetBase {

    public PolygonWidget() {
        super();
    }

    public PolygonWidget( WidgetModel model ) {
        super( model );
    }

    public void setup() {
	//Nicht sch�n aber wirksam:
	if ( !model.contains( NUMBER_OF_POINTS ) )
            new EditPolygonControl( this );
    }
    
    public ContextMenu getContextMenu() {
        ContextMenu m = super.getContextMenu();
        m.add( LT( "Edit path" ), new EditPathWidgetAction() );
        return m;
    }

    protected void paintBackground( Graphics g ) {
    }

    public boolean contains( int x, int y ) {
        if ( isLocked() )
            return false;
    	boolean b = super.contains( x, y );
    	Rectangle r = new Rectangle( x - AnimWidgetBase.TERMINAL_INVISIBLE_RADIUS,
                             y - AnimWidgetBase.TERMINAL_INVISIBLE_RADIUS,
                             2 * AnimWidgetBase.TERMINAL_INVISIBLE_RADIUS,
                             2 * AnimWidgetBase.TERMINAL_INVISIBLE_RADIUS );
    	Point pt = getCenter();
	b = b || r.contains( pt.getX() - getX(), pt.getY() - getY() );
    	return b;
    }

//    public AbstractDialog getPropertyDialog( WidgetModel model ) {
//        return new OrtsDialogPolygon( model );
//    }
		
		public PropertyDialogSheet getWinkelDialogSheet(PropertyDialog pd)
		{
			WinkelSheet s = new WinkelSheet(pd, LT("Angle"));
			s.enableShearAngle(false);
			return s;
		} 
			
    public Point2D getCenterFromModel( WidgetModel wm ) {
  	return super.getCenterFromModel( wm );
    }

    public Point2D getBoundsFromModel( WidgetModel wm ) {
  	return super.getBoundsFromModel( wm );
    }

    public Command getMoveCommand( WidgetModel wm, double x, double y ) {
        return new MovePolygonWidgetCommand( wm, x, y );
    }

    public Command getResizeCommand( WidgetModel wm, double w, double h ) {
        return new ResizePolygonWidgetCommand( wm, w, h );
    }

    public Command getRotateCommand( WidgetModel wm, double angle ) {
        return new RotateTransformWidgetCommand( wm, new Double ( angle ) );
    }

    public Command getShearCommand( WidgetModel wm, double angle ) {
        return null;
    }

    protected String getBoundsScript( WidgetModel wm ) {
    	return super.getBoundsScript( wm );
    }
}
