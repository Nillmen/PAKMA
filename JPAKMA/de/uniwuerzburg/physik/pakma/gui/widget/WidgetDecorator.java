package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.*;
import java.util.*;
import de.uniwuerzburg.physik.pakma.model.*;


/**
 *
 * @see Widget
 * @version $Revision: 1.7 $
 **/

public abstract class WidgetDecorator extends Widget {
    protected Widget widget;

    public WidgetDecorator( Widget widget ) {
        this( widget, Color.black );
    }

    public WidgetDecorator( Widget widget, Color c ) {
        this.widget = widget;
        this.color = c;
        this.model = widget.getModel();
        setBounds( widget.getBounds() );
        model.addObserver( this );
    }

    public Widget getWidget() {
        return widget;
    }

    public void remove() {
        model.deleteObserver( this );
        super.remove();
    }

    protected void update( Observable o ) {
        setBounds( model.getInt( WidgetModel.ATTR_X ),
                   model.getInt( WidgetModel.ATTR_Y ),
                   model.getInt( WidgetModel.ATTR_WIDTH ), 
                   model.getInt( WidgetModel.ATTR_HEIGHT ) );
    }

    protected void paintBackground( Graphics g ) {
    }
}
