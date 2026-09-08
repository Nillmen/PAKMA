package de.uniwuerzburg.physik.pakma.gui.control;

import java.awt.event.MouseEvent;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;


/**
 * PMWidgetControl ist der Controller, der standardm��ig beim Erzeugen
 * eines PMWidgets mit diesem verbunden wird. Beim Anklicken des
 * PMWidgets erzeugt dieser Controller den zugeh�rigen Modifier oder
 * zeigt das Kontextmen� an.
 *
 * @version $Revision: 1.10 $
 **/

public class PMWidgetControl extends WidgetControl {
    private ConnectionRubberbandStrategy band = null;

    public void mousePressed( MouseEvent e ) {
        if ( e.getSource() instanceof Widget && !e.isPopupTrigger() ) {
            View v = ((Widget)e.getSource()).getPanel().getView();
            if ( v!=null && v.getAttribute( View.VIEW_ATTR_TOOL )==PMView.TOOL_CONNECT ) {
                SelectionManager sm = v.getSelection();
                if ( sm!=null )
                    sm.clearSelection();
                band = new ConnectionRubberbandStrategy();
                band.beginRubberband( e );
                return;
            }
        }
        super.mousePressed( e );        
    }

    public void mouseClicked( MouseEvent e ) {
        if ( band!=null )
            mouseReleased( e );
        else
            super.mouseClicked( e );
    }

    public void mouseReleased( MouseEvent e ) {
        if ( band!=null ) {
            Command cmd = band.endRubberband( e );
            if ( cmd!=null && (e.getSource() instanceof Widget) )
                ((Widget)e.getSource()).getPanel().getView().execute( cmd );
            band = null;
        } else
            super.mouseReleased( e );
    }

    public void mouseMoved( MouseEvent e ) {
    }

    public void mouseDragged( MouseEvent e ) {
        if ( band!=null )
            band.dragRubberband( e );
        else
            super.mouseDragged( e );
    }
}
