package de.uniwuerzburg.physik.pakma.gui.widget;

import de.uniwuerzburg.physik.pakma.model.*;

public class SimpleWidget extends AnimWidgetBase {
    public SimpleWidget() {
        super();
    }

    public SimpleWidget( WidgetModel model ) {
        super( model );
    }

//      public void paintComponent( Graphics g ) {
//          super.paintComponent(g);
//          int w = getWidth() - 1;
//          int h = getHeight() - 1;
//          g.setColor( color );
//          g.fillRect( 0, 0, w, h );
//          g.setColor( Color.black );
//          g.drawRect( 0, 0, w, h );
//      }
}
