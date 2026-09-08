package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.*;
import java.util.*;
import java.awt.geom.*;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;
import de.uniwuerzburg.physik.pakma.gui.dlg.*;


public class OvalWidget extends ImageWidget {
    public final static String ATTR_STARTANGLE = "startAngle";
    public final static String ATTR_ARCANGLE = "arcAngle";
    public final static String ATTR_BORDERSTARTANGLE = "borderStartAngle";
    public final static String ATTR_BORDERARCANGLE = "borderArcAngle";
    private Stroke stroke = null;
    private String dashes = null;
    
    public OvalWidget() {
        super();
    }

    public OvalWidget( WidgetModel model ) {
        super( model );
    }

    public PropertyDialog createPropertyDialog() {
        PropertyDialog dlg = super.createPropertyDialog();
        dlg.addSheet( new DashedLineSheet( dlg, LT( "Border" ),
                                           VectorWidget.ATTR_LINE_DASHES,
                                           Widget.ATTR_BORDER,
                                           WidgetModel.ATTR_BORDER_COLOR ) );
        return dlg;
    }
    
    public void paintComponent( Graphics g ) {
        Graphics2D g2d = (Graphics2D)g;
        super.paintComponent( g );
        if ( getImage()==null ) {
            int w = (int)getPaintDimension().getX() - 1;
            int h = (int)getPaintDimension().getY() - 1;
            g.setColor( color );
            int aa = model.getInt( ATTR_ARCANGLE, -1 );
            if ( aa>=0 ) {
                int sa = model.getInt( ATTR_STARTANGLE, 0 );
                g.fillArc( 0, 0, w, h, sa, aa );
                if ( border>0 ) {
                    int b2 = border/2;
                    int bsa, baa = model.getInt( ATTR_BORDERARCANGLE, -1 );
                    if ( baa>=0 ) {
                        bsa = model.getInt( ATTR_BORDERSTARTANGLE, 0 );
                    } else {
                        baa = aa;
                        bsa = sa;
                    }
                    g.setColor( borderColor );
                    if ( stroke!=null )
                        g2d.setStroke( stroke );
                    g.drawArc( 0+b2, 0+b2, w-border, h-border, bsa, baa );
                }
            } else {
                g.fillOval( 0, 0, w, h );
                if ( border>0 ) {
                    int b2 = border/2;
                    g.setColor( borderColor );
                    if ( stroke!=null )
                        g2d.setStroke( stroke );
                    g.drawOval( 0+b2, 0+b2, w-border, h-border );
                }
            }
        }
    }

    protected void update( Observable o ) {
        int old_border = border;
        String old_dashes = dashes;
        super.update( o );
        dashes = model.getString( VectorWidget.ATTR_LINE_DASHES, null );
        if ( old_border!=border || cmpDashes( old_dashes, dashes ) ) {
            stroke = border>0?new DashStroke( dashes, border ):null;
            repaint();
        }
    }
    
    public void paintImage( Graphics g ) {
        Graphics2D g2d = (Graphics2D)g;
        // Clipping region, die das Image oval ausstempelt:
        int w = (int)getPaintDimension().getX() - 1;
        int h = (int)getPaintDimension().getY() - 1;
        GeneralPath gp = new GeneralPath();
        gp.append( new Ellipse2D.Double( 0, 0, w, h ), false );
        g2d.setClip( gp );
        super.paintImage( g );
    }

    public boolean contains( int x, int y ) {
        if ( isLocked() )
            return false;
        double rx = getWidth()/2, ry = getHeight()/2;
        x -= rx; y -= ry;
        return (x*x)/(rx*rx)+(y*y)/(ry*ry)<=1.0;
    }

    private boolean cmpDashes( String oldstr, String newstr ) {
        if ( oldstr==null )
            return newstr!=null;
        else
            return !oldstr.equals( newstr );
    }    
}
