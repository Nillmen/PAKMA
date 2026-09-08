package de.uniwuerzburg.physik.pakma.gui.command;


import java.awt.geom.Point2D;

import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.model.*;

/**
 *
 * Verschiebt den Mittelpunkt eines BorderWidgets nach posx, posy.
 *
 * Dieses Command geh�rt zu einer Gruppe alternativer
 * Commands f�r die Transformation von BorderWidgets.
 * 
 * Diese Commands sollen vorrangig in den Dialogen und zur
 * Laufzeit (also im PASCL-Skript) verwendet werden.
 *
 * Den Unterschied zu den zur Entwurfszeit verwendeten Commands
 * (ResizeTransformWidgetCommand, RotateTransformWidgetCommand, ...)
 * soll folgendes Beispiel erl�utern.
 *
 * Beispiel Resize (eines gedrehten Widgets):
 * Zur Entwurfszeit zieht man an den B�ppels und ver�ndert damit
 * die Gr��e des umgebenden Boundingrechtecks.
 * Im Dialog oder zur Laufzeit gibt man dagegen die tats�chlichen
 * Seitenl�ngen des gedrehten Objekts an.
 *
 * Die Bezeichnung des n-ten Punktes im Model ist p0n, angefangen bei
 * n=0.  Die erste Ziffer soll die Erweiterung auf Bezierkurven
 * erleichtern, bei denen eine Kurve durch drei Punkte charakterisert
 * ist, die dann z.B. p0n, p1n, p2n genannt werden koennen.
 *
 * @version $Revision: 1.8 $
 * @see Command
 **/

public class AlternMoveTransformCommand extends TransformCoordinateCommandBase {
    private double posx;
    private double posy;

    public AlternMoveTransformCommand( WidgetModel model, int posx, int posy ) {
        super( model );
        this.posx = posx;
        this.posy = posy;
    }

    public AlternMoveTransformCommand( WidgetModel model, double posx, double posy ) {
        super( model );
        this.posx = posx;
        this.posy = posy;
    }

    protected void doIt() {
    	if ( model==null ) return;
    	if ( !model.contains( TransformWidgetBase.NUMBER_OF_POINTS ) ) return;
    	if ( hasTrafo() ) {
    		Point2D pos = getTrafo().transformToScreen( posx, posy );
    		posx = pos.getX();
    		posy = pos.getY();
    		}
    	Point2D p0 = model.getPoint( "p00" );
    	Point2D p1 = model.getPoint( "p01" );
    	Point2D p2 = model.getPoint( "p02" );
    	Point2D p3 = model.getPoint( "p03" );
    	Point2D rot = model.getPoint( TransformWidgetBase.CENTER_OF_ROTATION );
    	double x = model.getDouble( WidgetModel.ATTR_X );
    	double y = model.getDouble( WidgetModel.ATTR_Y );
    	double w = model.getDouble( WidgetModel.ATTR_WIDTH );
    	double h = model.getDouble( WidgetModel.ATTR_HEIGHT );
    	double dx = posx - x;
    	double dy = posy - y;
    	if ( ( dx == 0.0 ) && ( dy == 0.0 ) ) return;
    	p0.setLocation( p0.getX() + dx, p0.getY() + dy );
    	p1.setLocation( p1.getX() + dx, p1.getY() + dy );
    	p2.setLocation( p2.getX() + dx, p2.getY() + dy );
    	p3.setLocation( p3.getX() + dx, p3.getY() + dy );
    	rot.setLocation( rot.getX() + dx, rot.getY() + dy );
    	model.beginTransaction();
    	model.setPoint( "p00", p0 );
    	model.setPoint( "p01", p1 );
    	model.setPoint( "p02", p2 );
    	model.setPoint( "p03", p3 );
    	model.setPoint( TransformWidgetBase.CENTER_OF_ROTATION, rot );
    	model.setDouble( WidgetModel.ATTR_X, x + dx );
    	model.setDouble( WidgetModel.ATTR_Y, y + dy );
    	model.endTransaction();
    }

    protected void undoIt() {
        doIt();
    }

    public String getDescription() {
        return "Move widget";
    }
}
