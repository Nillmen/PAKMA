package de.uniwuerzburg.physik.pakma.gui;

import java.util.*;
import java.awt.*;
import javax.swing.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.control.*;
import de.uniwuerzburg.physik.pakma.gui.action.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;
import de.uniwuerzburg.physik.pakma.pme.script.*;

public class PMView extends View {
    public final static Object TOOL_CONNECT = new Object();
    private Vector dsgnButtons = new Vector();
    private AbstractButton pointerBtn;
    private ToolBar toolbar;
    private ToolBar btnbar;

    public PMView( View parent, Document d, boolean presentation ) {
        super( parent, d, presentation );

        Container panel = new JPanel();

        setLayout( new BorderLayout() );
        add( panel, BorderLayout.CENTER );

        WidgetPanel wp = new DesignPanel( this, "PM" );
        //wp.setPlacement( new GridPlacement( 16 ) );
        wp.setBackground( Color.white );
        wp.setPreferredSize( new Dimension( 400, 400 ) );
        wp.setAntiAliased( Application.getApplication().getParam( "noantialias", null )==null );
        ControlStrategy ctrl = wp.getControl();
        wp.addMouseListener( ctrl );
        wp.addMouseMotionListener( ctrl );
        setContentPane( new JScrollPane( wp ) );
        setAttribute( View.VIEW_ATTR_CANVAS, wp );

        AbstractButton b;
        btnbar = new ToolBar( this );
        b = btnbar.addButton( "images/trash.gif",
                              new DeleteAllWidgetsAction( wp ) );
        b.setToolTipText( LT( "Delete all objects on this panel" ) );
        dsgnButtons.add( b );
        b = btnbar.addToggleButton( "images/grid.gif", new GridAction() );
        b.setToolTipText( LT( "Toggle grid" ) );
        dsgnButtons.add( b );

        setButtonBar( btnbar );

        toolbar = new ToolBar( this );
        ActionStrategy tba = new ToolbarAction();
        b = toolbar.addRadioButton( "images/pointer.gif", tba,
                                    new SetWidgetToolCommand( this, null ) );
        b.setToolTipText ( LT( "Selection tool" ) );
        pointerBtn = b;

        b = toolbar.addRadioButton( "images/pm_effectarrow.gif", tba,
                                    new SetWidgetToolCommand( this, TOOL_CONNECT, true ) );
        b.setToolTipText ( LT( "Effect Arrow" ) );
        toolbar.addSeparator();

        b = toolbar.addRadioButton( "images/pm_constant.gif", tba,
                                    new SetWidgetToolCommand( this,
                                             new PMConstantWidget() ) );
        b.setToolTipText ( LT( "Constant Widget" ) );
        b = toolbar.addRadioButton( "images/pm_function.gif", tba,
                                    new SetWidgetToolCommand( this,
                                             new PMFunctionWidget() ) );
        b.setToolTipText ( LT( "Function Widget" ) );
        b = toolbar.addRadioButton( "images/pm_accumulate.gif", tba,
                                    new SetWidgetToolCommand( this,
                                             new PMCumulateWidget() ) );
        b.setToolTipText ( LT( "Cumulate Widget" ) );
        b = toolbar.addRadioButton( "images/pm_variation.gif", tba,
                                    new SetWidgetToolCommand( this,
                                             new PMVariationWidget() ) );
        b.setToolTipText ( LT( "Variation Widget" ) );
        b = toolbar.addRadioButton( "images/pm_measure.gif", tba,
                                    new SetWidgetToolCommand( this,
                                             new PMMeasureWidget() ) );
        b.setToolTipText ( LT( "Measure Widget" ) );
        b = toolbar.addRadioButton( "images/pm_adopt.gif", tba,
                                    new SetWidgetToolCommand( this,
                                             new PMAdoptWidget() ) );
        b.setToolTipText ( LT( "Adopt Widget" ) );
        b = toolbar.addRadioButton( "images/pm_steer.gif", tba,
                                    new SetWidgetToolCommand( this,
                                             new PMSteerWidget() ) );
        b.setToolTipText ( LT( "Steer Widget" ) );
        b = toolbar.addRadioButton( "images/pm_trigger.gif", tba,
                                    new SetWidgetToolCommand( this,
                                             new PMTriggerWidget() ) );
        b.setToolTipText ( LT( "Trigger Widget" ) );
        if ( GraphView.WITH_PREVIEW_OBJECT ) {
            toolbar.addSeparator();
            b = toolbar.addRadioButton( "images/pm_graphview.gif", tba,
                                        new SetWidgetToolCommand( this,
                                            new PreviewPresentationWidget() ) );
            b.setToolTipText ( LT( "Animation Screenshot" ) );
        }
        toolbar.setVisible( !isPresentationMode() );
        setToolBar( toolbar );

        setPresentationMode( isPresentationMode() );
    }

    public void setPresentationMode( boolean mode ) {
        super.setPresentationMode( mode );
        toolbar.setVisible( !mode );
        btnbar.setVisible( !mode );
//          for ( int i=0; i<dsgnButtons.size(); i++ ) {
//              AbstractButton b = (AbstractButton)dsgnButtons.get( i );
//              b.setVisible( !mode );
//          }
        WidgetPanel c = (WidgetPanel)getAttribute( View.VIEW_ATTR_CANVAS );
        c.setDesignMode( !mode );
    }

    public void runtimeExecEvent( PASCLEvent event ) {
        switch ( event.getID() ) {
            case PASCLEvent.RUNTIME_START_EVENT:
                pointerBtn.doClick();
                break;
            case PASCLEvent.RUNTIME_STOP_EVENT:
                break;
        }
    }
    
    public void update( Observable o, Object arg ) {
    }
}
