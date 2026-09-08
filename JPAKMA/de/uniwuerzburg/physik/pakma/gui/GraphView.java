package de.uniwuerzburg.physik.pakma.gui;


import java.awt.BorderLayout;
import java.awt.Color;
import java.awt.Container;
import java.awt.Dimension;
import java.awt.geom.Point2D;
import java.util.Observable;
import java.util.Vector;
import javax.swing.AbstractButton;
import javax.swing.JPanel;
import javax.swing.JScrollPane;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.widget.gauges.*;
import de.uniwuerzburg.physik.pakma.gui.widget.graphwidget.*;
import de.uniwuerzburg.physik.pakma.gui.widget.plotter3d.*;
import de.uniwuerzburg.physik.pakma.gui.control.*;
import de.uniwuerzburg.physik.pakma.gui.action.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;
import de.uniwuerzburg.physik.pakma.pme.script.*;

public class GraphView extends View {
    public final static boolean WITH_PREVIEW_OBJECT = false;
    public final static boolean PMWIDGETS_IN_GRAPHVIEW = true;
    private Vector dsgnButtons = new Vector();
    private ToolBar toolbar;
    private AbstractButton pointerBtn;
    private ToolBar.CollapseButton modelButtons = null;
    private boolean prevDesignMode = false;

    protected ToolBarRadioButton createRadioButton( String image,
                                                    String tooltip,
                                                    ActionStrategy action,
                                                    Object tool ) {
        ToolBarRadioButton tb = new ToolBarRadioButton( image );
        tb.setArgument( tool );
        if ( action!=null )
            tb.addActionListener( action );
        if ( tooltip!=null )
            tb.setToolTipText( tooltip );
        return tb;
    }
    
    public GraphView( View parent, Document d, boolean presentation ) {
        super( parent, d, presentation );

        Container panel = new JPanel();

        setLayout( new BorderLayout() );
        add( panel, BorderLayout.CENTER );

        WidgetPanel wp = new DesignPanel( this, "GR" );
        //wp.setPlacement( new GridPlacement( 16 ) );
        wp.setBackground( Color.white );
        wp.setPreferredSize( new Dimension( 500, 600 ) );
        wp.setAntiAliased( Application.getApplication().getParam( "noantialias", null )==null );
        ControlStrategy ctrl = wp.getControl();
        wp.addMouseListener( ctrl );
        wp.addMouseMotionListener( ctrl );
        setContentPane( new JScrollPane( wp ) );
        setAttribute( View.VIEW_ATTR_CANVAS, wp );

        AbstractButton b;
        toolbar = new ToolBar( this );
        b = toolbar.addButton( "images/trash.gif",
                               new DeleteAllWidgetsAction( wp ) );
        b.setToolTipText( LT( "Delete all objects on this panel" ) );
        dsgnButtons.add( b );
        b = toolbar.addToggleButton( "images/grid.gif", new GridAction() );
        b.setToolTipText( LT( "Toggle grid" ) );
        dsgnButtons.add( b );
        b = toolbar.addButton( "images/wccenter.gif",
                               new WidgetControlCenterAction() );
        b.setToolTipText( LT( "Launch object control center" ) );
        dsgnButtons.add( b );
        b = toolbar.addButton( "images/groups.gif",
                               new GroupListAction() );
        b.setToolTipText( LT( "Edit groups" ) );
        b = toolbar.addButton( "images/clearcanvas.gif",
                               new ClearCanvasAction() );
        b.setToolTipText( LT( "Clear canvas from stamped objects" ) );
        setButtonBar( toolbar );

        toolbar = new ToolBar( this );
        ActionStrategy tba = new ToolbarAction();
        pointerBtn = toolbar.addRadioButton( "images/pointer.gif", tba,
                                             new SetWidgetToolCommand( this, null ) );
        pointerBtn.setToolTipText( LT( "Selection tool" ) );
        toolbar.addCollapsor( false );
/*
        JPanel tp = new JPanel( new TableLayout( "ll" ) );
        ToolBarRadioButton trb;
        trb = createRadioButton( "images/button.gif", LT( "Button" ),
                                 tba,
                                 new SetWidgetToolCommand( this,
                                                           new ButtonWidget() ) );
        tp.add( trb );
        trb = createRadioButton( "images/choice.gif", LT( "Radiobuttons" ),
                                 tba,
                                 new SetWidgetToolCommand( this,
                                                           new ChoiceWidget() ) );
        tp.add( trb );
        trb = createRadioButton( "images/option.gif", LT( "Checkboxes" ),
                                 tba,
                                 new SetWidgetToolCommand( this,
                                                           new OptionWidget() ) );
        tp.add( trb );
        trb = createRadioButton( "images/scrollbar.gif", LT( "Scrollbar" ),
                                 tba,
                                 new SetWidgetToolCommand( this,
                                                           new ScrollbarWidget() ) );
        tp.add( trb );
        trb = createRadioButton( "images/touchpad.gif", LT( "2D Input" ),
                                 tba,
                                 new SetWidgetToolCommand( this,
                                                           new TouchpadWidget() ) );
        tp.add( trb );
        trb = createRadioButton( "images/editfield.gif", LT( "Input field" ),
                                 tba,
                                 new SetWidgetToolCommand( this,
                                                           new EditWidget() ) );
        tp.add( trb );
        toolbar.addPanel( tp );
 */
        /**/
        b = toolbar.addRadioButton( "images/button.gif", tba,
                                    new SetWidgetToolCommand( this,
                                                              new ButtonWidget() ) );
        b.setToolTipText( LT( "Button" ) );
        b = toolbar.addRadioButton( "images/choice.gif", tba,
                                    new SetWidgetToolCommand( this,
                                                              new ChoiceWidget() ) );
        b.setToolTipText( LT( "Radiobuttons" ) );
        b = toolbar.addRadioButton( "images/option.gif", tba,
                                    new SetWidgetToolCommand( this,
                                                              new OptionWidget() ) );
        b.setToolTipText( LT( "Checkboxes" ) );
        b = toolbar.addRadioButton( "images/scrollbar.gif", tba,
                                    new SetWidgetToolCommand( this,
                                                              new ScrollbarWidget() ) );
        b.setToolTipText( LT( "Scrollbar" ) );
        b = toolbar.addRadioButton( "images/touchpad.gif", tba,
                                    new SetWidgetToolCommand( this,
                                                              new TouchpadWidget() ) );
        b.setToolTipText( LT( "2D Input" ) );
        b = toolbar.addRadioButton( "images/editfield.gif", tba,
                                    new SetWidgetToolCommand( this,
                                                              new EditWidget() ) );
        b.setToolTipText( LT( "Input field" ) );
         /**/
        toolbar.addCollapsor( false );
        b = toolbar.addRadioButton( "images/rect.gif", tba,
                                    new SetWidgetToolCommand( this,
                                                              new RectWidget() ) );
        b.setToolTipText( LT( "Rectangle" ) );
        b = toolbar.addRadioButton( "images/oval.gif", tba,
                                    new SetWidgetToolCommand( this,
                                                              new OvalWidget() ) );
        b.setToolTipText( LT( "Oval" ) );
        b = toolbar.addRadioButton( "images/labelrect.gif", tba,
                                    new SetWidgetToolCommand( this,
                                                              new LabeledWidget() ) );
        b.setToolTipText( LT( "Rectangle with labels" ) );
        b = toolbar.addRadioButton( "images/bar.gif", tba,
                                    new SetWidgetToolCommand( this,
                                                              new BarWidget() ) );
        b.setToolTipText( LT( "Bar" ) );
        b = toolbar.addRadioButton( "images/spring.gif", tba,
                                    new SetWidgetToolCommand( this,
                                                              new SpringWidget() ) );
        b.setToolTipText( LT( "Spring" ) );
        b = toolbar.addRadioButton( "images/fatarrow.gif", tba,
                                    new SetWidgetToolCommand( this,
                                                              new ArrowWidget() ) );
        b.setToolTipText( LT( "Arrow" ) );
        b = toolbar.addRadioButton( "images/simplearrow.gif", tba,
                                    new SetWidgetToolCommand( this,
                                                              new VectorWidget() ) );
        b.setToolTipText( LT( "Vector" ) );
        b = toolbar.addRadioButton( "images/chainarrow.gif", tba,
                                    new SetWidgetToolCommand( this,
                                                              new ChainVectorWidget() ) );
        b.setToolTipText( LT( "Chain vector" ) );
        b = toolbar.addRadioButton( "images/multiarrow.gif", tba,
                                    new SetWidgetToolCommand( this,
                                                              new MultiVectorWidget() ) );
        b.setToolTipText( LT( "Multi vector" ) );
        b = toolbar.addRadioButton( "images/poly.gif", tba,
                                    new SetWidgetToolCommand( this,
                                                              new PolygonWidget() ) );
        b.setToolTipText( LT( "Polygon" ) );
        b = toolbar.addRadioButton( "images/text.gif", tba,
                                    new SetWidgetToolCommand( this,
                                                              new TextWidget() ) );
        b.setToolTipText( LT( "Text" ) );
        b = toolbar.addRadioButton( "images/textarea.gif", tba,
                                    new SetWidgetToolCommand( this,
                                                              new TextAreaWidget() ) );
        b.setToolTipText( LT( "Formatted text" ) );
        toolbar.addCollapsor( true );
        b = toolbar.addRadioButton( "images/pinpoint.gif", tba,
                                    new SetWidgetToolCommand( this,
                                                              new PinWidget() ) );
        b.setToolTipText( LT( "Pin widget" ) );
        b = toolbar.addRadioButton( "images/graph.gif", tba,
                                    new SetWidgetToolCommand( this,
                                                              new GraphWidget() ) );
        b.setToolTipText( LT( "Graph" ) );
        b = toolbar.addRadioButton( "images/anagauge.gif", tba,
                                    new SetWidgetToolCommand( this,
                                                              new AnalogGaugeWidget() ) );
        b.setToolTipText( LT( "Analog gauge" ) );
        b = toolbar.addRadioButton( "images/lingauge.gif", tba,
                                    new SetWidgetToolCommand( this,
                                                              new LinearGaugeWidget() ) );
        b.setToolTipText( LT( "Linear gauge" ) );
        b = toolbar.addRadioButton( "images/diggauge.gif", tba,
                                    new SetWidgetToolCommand( this,
                                                              new DigitGaugeWidget() ) );
        b.setToolTipText( LT( "Digital gauge" ) );
        b = toolbar.addRadioButton( "images/thermgauge.gif", tba,
                                    new SetWidgetToolCommand( this,
                                                              new ThermometerWidget() ) );
        b.setToolTipText( LT( "Thermometer" ) );
        b = toolbar.addRadioButton( "images/mouse.gif", tba,
                                    new SetWidgetToolCommand( this,
                                                              new MouseMeasureWidget() ) );
        b.setToolTipText( LT( "Mouse measurement" ) );
        b = toolbar.addRadioButton( "images/coordinate.gif", tba,
                                    new SetWidgetToolCommand( this,
                                                              new CoordinateWidget() ) );
        b.setToolTipText( LT( "Coordinates" ) );
        if ( WITH_PREVIEW_OBJECT ) {
            b = toolbar.addRadioButton( "images/gr_modelview.gif", tba,
                                        new SetWidgetToolCommand( this,
                                                                  new PreviewPMWidget() ) );
            b.setToolTipText( LT( "Model preview" ) );
        }
        b = toolbar.addRadioButton( "images/plotter3d.gif", tba,
                                    new SetWidgetToolCommand( this,
                                                              new Plotter3DWidget() ) );
        b.setToolTipText( LT( "3D Graph" ) );
        b = toolbar.addRadioButton( "images/imagematrix.gif", tba,
                                    new SetWidgetToolCommand( this,
                                                              new MultiImageWidget() ) );
        b.setToolTipText( LT( "Image matrix" ) );

        if ( PMWIDGETS_IN_GRAPHVIEW ) {
            modelButtons = toolbar.addCollapsor( true );
            b = toolbar.addRadioButton( "images/pm_effectarrow.gif", tba,
                                        new SetWidgetToolCommand( this, PMView.TOOL_CONNECT, true ) );
            b.setToolTipText ( LT( "Effect Arrow" ) );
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
        }
        
        toolbar.setVisible( !isPresentationMode() );
        setToolBar( toolbar );

        setPresentationMode( isPresentationMode() );
    }

    public void setPresentationMode( boolean mode ) {
        super.setPresentationMode( mode );

        toolbar.setVisible( !mode );
        for ( int i=0; i<dsgnButtons.size(); i++ ) {
            AbstractButton b = (AbstractButton)dsgnButtons.get( i );
            b.setVisible( !mode );
        }
        WidgetPanel c = (WidgetPanel)getAttribute( View.VIEW_ATTR_CANVAS );
        c.setDesignMode( !mode );

        GroupFrame gf = GroupListAction.getGroupFrame();
        if ( gf!=null )
            gf.setPresentationMode( mode );
    }

    public void runtimeExecEvent( PASCLEvent event ) {
        WidgetPanel c = (WidgetPanel)getAttribute( View.VIEW_ATTR_CANVAS );
        switch ( event.getID() ) {
        case PASCLEvent.RUNTIME_START_EVENT:
            prevDesignMode = c.isDesignMode();
            c.setDesignMode( false );
            // Wenn beim Skriptstart automatisch die gestempelten Objekte
            // entfernt werden sollen, dann die n?chste Zeile aktivieren:
            //   c.clearStampCanvas();
            pointerBtn.doClick();
            break;
        case PASCLEvent.RUNTIME_STOP_EVENT:            
            c.setDesignMode( prevDesignMode );
            break;
        }
    }

    public void setDisplayAll( boolean b ) {
        Object o = getAttribute( View.VIEW_ATTR_CANVAS );
        if ( o!=null && o instanceof WidgetPanel ) {
            ((WidgetPanel)o).setDisplayAll( b );
        }
    }

    public void update( Observable o, Object arg ) {
        if ( arg==null ) {
            // zuerst gestempelte Objekte entfernen
            WidgetPanel c = (WidgetPanel)getAttribute( View.VIEW_ATTR_CANVAS );
            if ( c!=null )
                c.clearStampCanvas();

            // alle Models wurden geloescht, bzw. eingelesen
            Document d = getDocument();
            if ( d==null )
                return;

            WidgetModel m = (WidgetModel)d.get( SettingsModel.MODEL_SETTINGS );
            if ( m==null )
                return;

            boolean b = m.getBoolean( SettingsModel.ATTR_RESTORE_FRAME_SIZE, true );
            if ( b ) {
                Point2D p = m.getPoint( SettingsModel.ATTR_FRAME_SIZE,
                                        null );
                if ( p!=null )
                    Application.getApplication().setFrameSize(
                                    new Dimension( (int)p.getX(), (int)p.getY() ) );
            }
        } else if ( modelButtons!=null ) {
            try {
                WidgetModel m = (WidgetModel)arg;
                if ( m.getName()==SettingsModel.MODEL_SETTINGS ) {
                    boolean show = m.getBoolean( SettingsModel.ATTR_MODEL_IN_ANIMATION, false );
                    if ( show==modelButtons.isHidden() )
                        modelButtons.setHidden( !show );
                }
            } catch( Exception e ) {
            }
        }
        super.update( o, arg );
    }
}
