package de.uniwuerzburg.physik.pakma.gui.command;

import java.awt.*;
import java.awt.geom.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.model.*;

/**
 * ResizeTransformWidgetCommand
 *
 * Verschiebt / streckt ein Polygon inklusive Drehpunkt.
 * Sowohl eine Verschiebung als auch eine Dehnung des Polygons
 * werden durch den Parameter <code>bounds</code> beschrieben.
 * <code>bounds</code> ist absolut zum Panel.
 *
 * Die Bezeichnung des n-ten Punktes im Model ist p0n, angefangen bei
 * n=0.  Die erste Ziffer soll die Erweiterung auf Bezierkurven
 * erleichtern, bei denen eine Kurve durch drei Punkte charakterisert
 * ist, die dann z.B. p0n, p1n, p2n genannt werden koennen.
 *
 * @version $Revision: 1.11 $
 * @see Command, AffineTransform
 **/

public class ResizeTransformWidgetCommand extends Command {
    private WidgetModel model;
    private Point2D pos;
    private Point2D size;

    public ResizeTransformWidgetCommand( WidgetModel model, Rectangle bounds ) {
        this.model = model;
        if ( bounds!=null ) {
            pos = new Point2D.Double( bounds.x, bounds.y );
            size = new Point2D.Double( bounds.width, bounds.height );
        } else {
            pos = null;
            size = null;
        }
    }

    public ResizeTransformWidgetCommand( WidgetModel model, Point2D pos, Point2D size ) {
        this.model = model;
        this.pos = pos;
        this.size = size;
    }

    protected void doIt() {
    	Point2D oldPos = new Point2D.Double( 
                               model.getDouble( WidgetModel.ATTR_X ),
                               model.getDouble( WidgetModel.ATTR_Y ) );
        Point2D oldSize = new Point2D.Double(
                               model.getDouble( WidgetModel.ATTR_WIDTH ),
                               model.getDouble( WidgetModel.ATTR_HEIGHT ) );
        //1. Lesen des Path (incl. Drehpunkt am Ende) aus dem model.
        //2. Transformieren der entsprechenden Shape.
        //3. Schreiben der Shape ins model.
        //4. Schreiben der Bounds ins model.
        if ( model!=null && ( pos!=null || size!=null ) ) {
            double x, y, w, h;
            if ( pos==null ) {
                x = model.getDouble( WidgetModel.ATTR_X );
                y = model.getDouble( WidgetModel.ATTR_Y );
            } else {
                x = pos.getX();
                y = pos.getY();
            }
            if ( size==null ) {
                w = model.getDouble( WidgetModel.ATTR_WIDTH );
                h = model.getDouble( WidgetModel.ATTR_HEIGHT );
            } else {
                w = size.getX();
                h = size.getY();
            }
            if ( model.contains( TransformWidgetBase.NUMBER_OF_POINTS )
                 && model.contains( TransformWidgetBase.CENTER_OF_ROTATION ) ) {
                //1:
                Point2D pt;
                Rectangle2D rect;
                GeneralPath path = new GeneralPath();
                int n = model.getInt( TransformWidgetBase.NUMBER_OF_POINTS );
                pt = model.getPoint( "p00" );
                path.moveTo( (float) pt.getX(), (float) pt.getY() );
                for ( int i=1; i<n; i++ ) {
                    pt = model.getPoint( "p0"+i );
                    path.lineTo( (float) pt.getX(), (float) pt.getY() );
                }
                rect = path.getBounds();
                pt = model.getPoint( TransformWidgetBase.CENTER_OF_ROTATION );
                path.lineTo( (float) pt.getX(), (float) pt.getY() );
                //2:
                Shape shape = path;
                if ( ( rect.getWidth() != 0 ) && ( rect.getHeight() != 0 ) ) {
                    AffineTransform at = new AffineTransform();
                    at.setToTranslation( -rect.getX(), -rect.getY() );
                    shape = at.createTransformedShape( shape );
                    at.setToScale( w / rect.getWidth(), h / rect.getHeight() );
                    shape = at.createTransformedShape( shape );
                    at.setToTranslation( x, y );
                    shape = at.createTransformedShape( shape );
                }
                //3:
                PathIterator pathIt = shape.getPathIterator(null);
                float[] coords = new float[6];
                model.beginTransaction();
                for (int i=0; i<n; i++) {
                    pathIt.currentSegment(coords);
                    model.setPoint( "p0"+i,
                                    new Point2D.Double( (double)
                                                        coords[0],
                                                        (double) coords[1] ) );
                    pathIt.next();
                }
                pathIt.currentSegment(coords);
                model.setPoint( TransformWidgetBase.CENTER_OF_ROTATION,
                                new Point2D.Double( (double) coords[0],
                                                    (double) coords[1] ) );
                //4:
                //Die folgenden Eintragungen enthalten die Abmessungen des
                //Boundingrechtecks und sollten als NUR-LESEN-Eigenschaften
                //verstanden werden:
               	model.setDouble( WidgetModel.ATTR_X, x );
               	model.setDouble( WidgetModel.ATTR_Y, y );
               	model.setDouble( WidgetModel.ATTR_WIDTH, w );
               	model.setDouble( WidgetModel.ATTR_HEIGHT, h );
                model.endTransaction();
            }
        }
        pos = oldPos;
        size = oldSize;
    }

    protected void undoIt() {
        doIt();
    }

    public String getDescription() {
        return "Resize widget";
    }
}
