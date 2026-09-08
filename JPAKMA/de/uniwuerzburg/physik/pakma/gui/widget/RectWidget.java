package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.*;
import java.awt.geom.*;
import java.util.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;
import de.uniwuerzburg.physik.pakma.gui.dlg.*;

public class RectWidget extends ImageWidget {
    private Stroke stroke = null;
    private String dashes = null;

    public RectWidget() {
        super();
    }

    public RectWidget( WidgetModel model ) {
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
            Point2D p = getPaintDimension();
            int w = (int)p.getX();
            int h = (int)p.getY();
            g.setColor( color );
            g.fillRect( 0, 0, w, h );
            if ( border>0 ) {
                g.setColor( borderColor );
                if ( stroke!=null )
                    g2d.setStroke( stroke );
                int border2 = border/2;
                g.drawRect( 0+border2, 0+border2, w-border, h-border );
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
        }
    }

    private boolean cmpDashes( String oldstr, String newstr ) {
        if ( oldstr==null )
            return newstr!=null;
        else
            return !oldstr.equals( newstr );
    }
}
