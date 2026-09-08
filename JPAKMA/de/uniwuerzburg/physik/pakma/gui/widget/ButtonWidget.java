package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.event.ActionEvent;
import java.awt.event.ActionListener;
import java.net.URL;
import java.util.Observable;
import javax.swing.ImageIcon;
import javax.swing.JButton;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.dlg.*;


public class ButtonWidget extends InteractiveWidgetBase {
    public final static String ATTR_TEXT = "text";
    public final static String ATTR_ICON = "iconfile";
    public final static String ATTR_STARTBTN = "startButton";
    public final static String ATTR_LOOPBTN = "loopButton";
    public final static String ATTR_ACTION_PRESSED = "actionPressed";
    public final static String ATTR_ACTION_RELEASED = "actionReleased";
    protected ImageIcon icon = null;
    protected URL iconURL;

    public ButtonWidget() {
        super();
    }

    public ButtonWidget( WidgetModel model ) {
        super( model );
    }

    protected void addInteractiveWidgetDialogSheets( PropertyDialog dlg ) {
        dlg.addSheet( new ButtonDialogSheet( dlg, model.getName() ),
                      PropertyDialog.FRONT );
    }			

    public void setText( String text ) {        
        if ( getButton()!=null && getButton().getText()!=text )
            getButton().setText( text );
    }

    public String getText() {
        return getButton()==null?"":getButton().getText();
    }

    protected void setup() {
        super.setup();
        add( setInteractiveComponent( new Button( "" ) ) );
        getButton().addActionListener( new ButtonAction() );
    }

    protected void update( Observable o ) {
        super.update( o );
        setText( model.getString( ATTR_TEXT ) );
        URL url = model.getURL( ATTR_ICON );
        if ( iconURL!=url )
            setIcon( url );
        if ( getButton()!=null )
            getButton().setForeground( color );
    }

    protected Button getButton() {
        return (Button)getInteractiveComponent();
    }
    
    public void setIcon( URL url ) {
        if ( url==null ) removeIcon();
        else {
            ImageIcon ic = new ImageIcon( url );
            if ( ic!=null ) {
                icon = ic;
                iconURL = url;
                getButton().setIcon( icon );
                repaint();
            }
        }
    }
    
    public void removeIcon() {
        icon = null;
        iconURL = null;
        getButton().setIcon( null );
        repaint();
    }

    public ImageIcon getIcon() {
        return icon;
    }

    public String getScript( WidgetModel wm ) {
        String s = super.getScript( wm );
        if ( wm!=null ) {
            if ( wm.getBoolean( ATTR_LOOPBTN ) )
                s = addWaitCode( wm, s );
            String p = wm.getString( ATTR_ACTION_PRESSED, null );
            String r = wm.getString( ATTR_ACTION_RELEASED, null );
            s = addStateCode( wm, s, p, r );
        }
        return s;
    }

    public String getSetupScript( WidgetModel wm ) {
        String s = super.getSetupScript( wm );
        if ( wm!=null && wm.getBoolean( ATTR_STARTBTN ) )
            s = addWaitCode( wm, s );
        return s;
    }

    protected String addStateCode( WidgetModel wm, String script, String pressed, String released ) {
        script = (script==null)?"":script+"\n";
        if ( pressed==null && released!=null ) {
            script += "if not ButtonPressed( <"+wm.getDisplayName()+"> ) then begin\n";
            script += "\t"+released+"\n";
            script += "end";
        } else if ( pressed!=null ) {
            script += "if ButtonPressed( <"+wm.getDisplayName()+"> ) then begin\n";
            script += "\t"+pressed+"\n";
            script += "end";
            if ( released!=null ) {
                script += " else begin\n";
                script += "\t"+released+"\n";
                script += "end";
            }
        }
        return script;
    }

    protected String addWaitCode( WidgetModel wm, String script ) {
        script = (script==null)?"":script+"\n";
        return script+"while not ButtonPressed( <"+wm.getDisplayName()+"> ) do wait( 1 );";
    }

    class ButtonAction implements ActionListener {
        public void actionPerformed( ActionEvent e ) {
            setValue( getValue() + 1 );
        }
    }
}

class Button extends JButton {
    public Button( String text ) {
        super( text );
    }
}
