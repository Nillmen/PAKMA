/*
 * Parser fuer PASCL
 *
 * Stefan Schoenberger
 */
package de.uniwuerzburg.physik.pakma.pme.script;

import java.util.*;
import java.io.*;
import java.net.URL;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.Application;
import de.uniwuerzburg.physik.pakma.pme.script.BuiltInFunctions;

public class PASCLParser {
    private Vector eventListener = new Vector();
    private Vector includeFiles = null;
    private Stack loops = null;
    private Stack subs = null;
    private LocalVarTable locals = null;
    private PASCLInterpreter interpreter;
    private PASCLScanner scanner;
    private BuiltInFunctions ftable;
    private Operators ops;
    private ModelTable models;
    private TokenReader tr;
    private CodeOptimizer optimizer;
    private Script script;
    private VarTable vars;
    private int warnings = 0;
    private int errors = 0;

    public PASCLParser( PASCLInterpreter interpreter, PASCLScanner scanner ) {
        this( interpreter, scanner, null );
    }

    public PASCLParser( PASCLInterpreter interpreter, PASCLScanner scanner,
                        CodeOptimizer optimizer ) {
        this.scanner = scanner;
        this.interpreter = interpreter;
        this.optimizer = optimizer;
        init( interpreter, scanner );
        createEnvironment( interpreter );
    }

    public PASCLParser( Script script, PASCLInterpreter interpreter, PASCLScanner scanner ) {
        this.scanner = scanner;
        this.interpreter = interpreter;
        this.optimizer = null;
        init( interpreter, scanner );
        initEnvironment( interpreter, script );
    }
    
    protected void init( PASCLInterpreter interpreter, PASCLScanner scanner ) {
        this.ftable = interpreter.getBuiltInFunctions();
        this.ops = new Operators( interpreter );
        this.tr = new TokenReader( scanner );
    }
    
    protected void createEnvironment( PASCLInterpreter interpreter ) {
        vars = new VarTable( interpreter );
        models = new ModelTable( interpreter );
        script = new Script( null, new LocalVarStack( interpreter ),
                                    vars, models );
        script.setDocument( interpreter.getDocument() );
    }

    protected void initEnvironment( PASCLInterpreter i, Script s ) {
        vars = s.getVars();
        models = s.getModels();
        script = s;
    }
    
    public Script parse() {
        warnings = errors = 0;
        includeFiles = new Vector();
        loops = new Stack();
        subs = new Stack();
        ScriptNode s = optimize( p_program() );
        script.setScript( errors==0?s:ScriptNode.NULL );
        return script;
    }

    public ScriptNode parseOnly() {
        warnings = errors = 0;
        includeFiles = new Vector();
        loops = new Stack();
        subs = new Stack();
        return optimize( p_program() );
    }
    
    protected void recover( int id ) {
        while ( true ) {
            Token t = tr.nextToken();
            if ( t==Token.EOF || t.getID()==id ) {
                tr.ungetToken( t );
                break;
            }
        }
    }

    protected ScriptNode optimize( ScriptNode node ) {
        if ( optimizer!=null )
            node = optimizer.run( node );
        return node;
    }

    protected LoopScriptNode peekLoop() {
        if ( loops.empty() )
            return null;
        else
            return (LoopScriptNode)loops.peek();
    }

    protected LoopScriptNode popLoop() {
        if ( loops.empty() )
            return null;
        else
            return (LoopScriptNode)loops.pop();
    }

    protected LoopScriptNode pushLoop( LoopScriptNode l ) {
        loops.push( l );
        return l;
    }

    protected UserdefinedFunctionNode peekSub() {
        if ( subs.empty() )
            return null;
        else
            return (UserdefinedFunctionNode)subs.peek();
    }

    protected UserdefinedFunctionNode popSub() {
        if ( subs.empty() )
            return null;
        else
            return (UserdefinedFunctionNode)subs.pop();
    }

    protected UserdefinedFunctionNode pushSub( UserdefinedFunctionNode f ) {
        subs.push( f );
        return f;
    }

    public void addEventListener( PASCLCompileEventListener l ) {
        if ( !eventListener.contains( l ) )
            eventListener.add( l );
    }

    public void removeEventListener( PASCLCompileEventListener l ) {
        eventListener.remove( l );
    }

    protected void fireEvent( PASCLEvent e ) {
        Object listener[] = eventListener.toArray();
        for ( int i=0; i<listener.length; i++ ) {
            PASCLCompileEventListener l =
                (PASCLCompileEventListener)listener[i];
            switch ( e.getID() ) {
            case PASCLEvent.COMPILE_ERROR_EVENT:
            case PASCLEvent.COMPILE_WARNING_EVENT:
                l.compileEvent( e );
                break;
            }
        }
    }

    protected void errorMsg( String msg ) {
        errors++;
        fireEvent( new PASCLEvent( null,
                                   PASCLEvent.COMPILE_ERROR_EVENT,
                                   -1, -1, -1,
                                   "Error: "+msg ) );
    }

    protected void errorMsg( Token tok, String msg ) {
        errors++;
        fireEvent( new PASCLEvent( tok,
                                   PASCLEvent.COMPILE_ERROR_EVENT,
                                   tok.getPosition(),
                                   tok.getColumn(),
                                   tok.getRow(),
                                   "Syntax error: "+msg ) );
    }

    protected void warningMsg( String msg ) {
        warnings++;
        fireEvent( new PASCLEvent( null,
                                   PASCLEvent.COMPILE_WARNING_EVENT,
                                   -1, -1, -1,
                                   "Warning: "+msg ) );
    }

    protected void warningMsg( Token tok, String msg ) {
        warnings++;
        fireEvent( new PASCLEvent( tok,
                                   PASCLEvent.COMPILE_WARNING_EVENT,
                                   tok.getPosition(),
                                   tok.getColumn(),
                                   tok.getRow(),
                                   "Warning: "+msg ) );
    }

    public int getErrorCount() {
        return errors;
    }

    public int getWarningCount() {
        return warnings;
    }

    protected ScriptNode p_program() {
        Token t = tr.peekToken();
        StatementNode retval = new StatementNode();
        int i=0;

        while ( t!=Token.EOF ) {
            switch ( t.getID() ) {
            case PASCLScanner.T_SUB:
                FunctionNode sub = p_subroutine();
                if ( sub!=null )
                    if ( !ftable.add( sub ) )
                        errorMsg( t, "subroutine '"
                                  +sub.getName()+"' already defined" );
                break;
            case PASCLScanner.T_INCLUDE:
                p_include();
                break;
            default:
                ScriptNode stmt = p_statement();
                if ( stmt!=null && stmt!=ScriptNode.NULL )
                    retval.addArg( -1, stmt );
                break;
            }
            t = tr.peekToken();
            if ( i++>10000 ) {
                System.out.println( "Emergency break-out" );
                break;
            }
        }

        return retval.getArgCount()==0?ScriptNode.NULL:retval;
    }

    protected void p_include() {
        Token t = tr.nextToken();

        if ( t.getID()==PASCLScanner.T_INCLUDE ) {
            t = tr.nextToken();
            if ( t.getID()==PASCLScanner.T_STRING ) {
                String s = t.getText();
                URL url = null;
                try {
                    url = new URL( (URL)scanner.getID(), s );
                } catch ( Exception re ) {
                    url = null;
                }
                if ( url==null )
                    url = Application.getResource( s );
                if ( url==null ) {
                    errorMsg( t, "include file '"
                              +t.getText()+"' not found" );
                } else {
                    s = url.toString();
                    if ( includeFiles.contains( s ) )
                        warningMsg( t, "include file '"+s+"' already read" );
                    else {
                        try {
                            Reader r = new BufferedReader(
                                              new InputStreamReader(
                                                   url.openStream() ) );
                            scanner.processInclude( r, url );
                            includeFiles.add( s );
                        } catch ( IOException e ) {
                            errorMsg( t, "unable to read include file '"
                                      +url+"'" );
                        }
                    }
                }
            } else {
                errorMsg( t, "include file name expected, found '"
                          +t.getText()+"'" );
                recover( PASCLScanner.T_EOS );
            }
        }
    }

    protected UserdefinedFunctionNode p_subroutine() {
        Token t = tr.nextToken();
        UserdefinedFunctionNode retval = null;

        if ( t.getID()==PASCLScanner.T_SUB ) {
            t = tr.nextToken();
            if ( t.getID()==PASCLScanner.T_IDENT ) {
                locals = new LocalVarTable();
                retval = new UserdefinedFunctionNode( script, t.getText(), locals );
                pushSub( retval );
                try {
                    t = tr.nextToken();
                    if ( t.getID()==PASCLScanner.T_LPAREN ) {
                        p_sub_param( retval );
                        t = tr.nextToken();
                        if ( t.getID()==PASCLScanner.T_RPAREN ) {
                            retval.setBody( p_blockstatement() );
                        } else {
                            errorMsg( t, "')' expected, found '"
                                      +t.getText()+"'" );
                            recover( PASCLScanner.T_BEGIN );
                            retval = null;
                        }
                    } else {
                        errorMsg( t, "'(' expected, found '"
                                  +t.getText()+"'" );
                        recover( PASCLScanner.T_EOS );
                        retval = null;
                    }
                } finally {
                    popSub();
                    locals = null;
                }
            } else {
                errorMsg( t, "identifier expected, found '"+t.getText()+"'" );
                recover( PASCLScanner.T_EOS );
                retval = null;
            }
        }
        return retval;
    }

    protected void p_sub_param( UserdefinedFunctionNode sub ) {
        Token t = tr.nextToken();

        if ( t.getID()==PASCLScanner.T_RPAREN ) {
            tr.ungetToken( t );
            return;
        }

        while ( true ) {
            if ( t.getID()!=PASCLScanner.T_IDENT ) {
                errorMsg( t, "identifier expected, found '"
                          +t.getText()+"'" );
                recover( PASCLScanner.T_RPAREN );
                break;
            }

            int id = locals.getID( t.getText() );
            ScriptNode var = new LocalVarScriptNode( script.getStack(), id );
            sub.addArg( -1, var );

            t = tr.nextToken();
            if ( t.getID()==PASCLScanner.T_RPAREN ) {
                tr.ungetToken( t );
                break;
            } else if ( t.getID()!=PASCLScanner.T_COMMA ) {
                errorMsg( t, "',' or ')' expected, found '"+
                          t.getText()+"'" );
                recover( PASCLScanner.T_RPAREN );
                break;
            }

            t = tr.nextToken();
        }
    }

    protected ScriptNode p_statement() {
        Token t = tr.nextToken();
        ScriptNode retval = ScriptNode.NULL;

        switch ( t.getID() ) {
        case PASCLScanner.T_LOCKED:
            retval = new LockedScriptNode( ftable.getInterpreter() );
            retval.addArg( 0, p_statement() );
            break;
        case PASCLScanner.T_TIMED:
            retval = new TimedScriptNode( ftable.getInterpreter() );
            t = tr.peekToken();
            if ( t.getID()==PASCLScanner.T_LPAREN )
                ((TimedScriptNode)retval).setTimestep( p_expression() );
            retval.addArg( 0, p_statement() );
            break;
        case PASCLScanner.T_LOCAL:
            tr.ungetToken( t );
            retval = p_var_declaration();
            break;
        case PASCLScanner.T_CONST:
            tr.ungetToken( t );
            retval = p_const_declaration();
            break;
        default:
            tr.ungetToken( t );
            retval = p_simple_statement();
            break;
        }

        return retval;
    }

    protected ScriptNode p_var_declaration() {
        Token t = tr.nextToken();
        ScriptNode retval = ScriptNode.NULL;

        if ( t.getID()==PASCLScanner.T_LOCAL ) {
            retval = new StatementNode();
            while ( true ) {
                t = tr.nextToken();
                if ( t.getID()!=PASCLScanner.T_IDENT ) {
                    errorMsg( t, "identifier expected, found '"
                              +t.getText()+"'" );
                    recover( PASCLScanner.T_EOS );
                    break;
                }

                if ( vars.isConst( t.getText() ) ) {
                    errorMsg( t, "'"+t.getText()
                              +"' already defined as constant" );
                    recover( PASCLScanner.T_EOS );
                    break;
                }

                ScriptNode variable = ScriptNode.NULL;

                if ( locals!=null ) {
                    if ( locals.hasVar( t.getText() ) ) {
                        errorMsg( t, "'"+t.getText()
                                  +"' already defined as local variable" );
                    }
                    int id = locals.getID( t.getText() );
                    variable = new LocalVarScriptNode( script.getStack(), id );
                } else {
                    variable = new VarScriptNode( new VarDataObj( vars,
                                                                  t.getText() ) );
                }

                t = tr.nextToken();
                if ( t.getID()==PASCLScanner.T_ASSIGN ) {
                    tr.ungetToken( t );
                    ScriptNode op = p_assignop();
                    op.addArg( 0, variable );
                    op.addArg( 1, p_expression() );
                    retval.addArg( -1, op );
                    t = tr.nextToken();
                }

                if ( t.getID()==PASCLScanner.T_EOS )
                    break;
                else if ( t.getID()!=PASCLScanner.T_COMMA ) {
                    errorMsg( t, "',' or ';' expected, found '"+
                              t.getText()+"'" );
                    recover( PASCLScanner.T_EOS );
                    break;
                }
            }
            //retval = (retval.getArgCount()==0)?ScriptNode.NULL:retval;
        } else
            tr.ungetToken( t );

        return retval;
    }

    protected ScriptNode p_const_declaration() {
        Token t = tr.nextToken();
        ScriptNode retval = ScriptNode.NULL;

        if ( t.getID()==PASCLScanner.T_CONST ) {
            retval = new StatementNode();
            while ( true ) {
                t = tr.nextToken();
                if ( t.getID()!=PASCLScanner.T_IDENT ) {
                    errorMsg( t, "identifier expected, found '"
                              +t.getText()+"'" );
                    recover( PASCLScanner.T_EOS );
                    break;
                }

                if ( vars.isDefined( t.getText() ) ) {
                    errorMsg( t, "'"+t.getText()+"' already defined" );
                    recover( PASCLScanner.T_EOS );
                    break;
                } else
                    vars.createConst( t.getText() );

                ScriptNode var = new VarScriptNode( new VarDataObj( vars,
                                                           t.getText() ) );

                t = tr.nextToken();
                if ( t.getID()==PASCLScanner.T_ASSIGN ) {
                    tr.ungetToken( t );
                    ScriptNode op = p_assignop();
                    op.addArg( 0, var );
                    op.addArg( 1, p_expression() );
                    retval.addArg( -1, op );
                    t = tr.nextToken();
                } else {
                    errorMsg( t, "const initialization expected" );
                    recover( PASCLScanner.T_EOS );
                    break;
                }

                if ( t.getID()==PASCLScanner.T_EOS )
                    break;
                else if ( t.getID()!=PASCLScanner.T_COMMA ) {
                    errorMsg( t, "',' or ';' expected, found '"+
                              t.getText()+"'" );
                    recover( PASCLScanner.T_EOS );
                    break;
                }
            }
        } else
            tr.ungetToken( t );

        return retval;
    }

    protected ScriptNode p_simple_statement() {
        Token t = tr.peekToken();
        ScriptNode retval;

        if ( t.getID()==PASCLScanner.T_EOS ) {
            retval = ScriptNode.NULL;
            tr.nextToken();
        } else if ( t.getID()==PASCLScanner.T_BEGIN ) {
            retval = p_blockstatement();
        } else if ( t.getID()==PASCLScanner.T_WHILE ) {
            retval = p_while_statement();
        } else if ( t.getID()==PASCLScanner.T_FOR ) {
            retval = p_for_statement();
        } else if ( t.getID()==PASCLScanner.T_LOOP ) {
            retval = p_loop_statement();
        } else if ( t.getID()==PASCLScanner.T_IF ) {
            retval = p_if_statement();
        } else if ( t.getID()==PASCLScanner.T_CASE ) {
            retval = p_case_statement();
        } else if ( t.getID()==PASCLScanner.T_BREAK ||
                    t.getID()==PASCLScanner.T_CONTINUE ) {
            retval = p_loop_control();
        } else if ( t.getID()==PASCLScanner.T_RETURN ) {
            retval = p_return();
        } else {
            Token tt = t;
            retval = p_expression();
            ScriptNode op = p_assignop();
            if ( op!=null ) {
                if ( (retval instanceof LValueScriptNode)
                     || (retval instanceof ArrayScriptNode) ) {
                    op.addArg( 0, retval );
                    retval = op;
                    op.addArg( 1, p_expression() );
                } else {
                    errorMsg( t, "lvalue expected" );
                    recover( PASCLScanner.T_EOS );
                }
            }
            t = tr.nextToken();
            if ( t.getID()!=PASCLScanner.T_EOS ) {
                errorMsg( t, "';' expected, found '"+t.getText()+"'" );
                recover( PASCLScanner.T_EOS );
            }
            if ( op==null && (retval instanceof EQFunctionNode) )
                warningMsg( tt, "possible mix-up of ':=' and '='" );
            retval = new StopScriptNode( interpreter, retval );
        }
        return retval;
    }

    protected ScriptNode p_return() {
        Token t = tr.nextToken();
        ScriptNode retval;

        if ( t.getID()==PASCLScanner.T_RETURN ) {
            UserdefinedFunctionNode sub = peekSub();
            if ( sub==null ) {
                errorMsg( t, "'return' outside of subroutine" );
                recover( PASCLScanner.T_EOS );
                retval = ScriptNode.NULL;
            } else {
                retval = new ReturnFromSubNode( sub );
                retval.addArg( 0, p_expression() );
            }
            t = tr.nextToken();
            if ( t.getID()!=PASCLScanner.T_EOS ) {
                errorMsg( t, "';' expected, found '"+t.getText()+"'" );
                recover( PASCLScanner.T_EOS );
            }
        } else {
            tr.ungetToken( t );
            retval = ScriptNode.NULL;
        }

        return retval;
    }

    protected ScriptNode p_loop_control() {
        Token t = tr.nextToken();
        ScriptNode retval;

        if ( t.getID()==PASCLScanner.T_BREAK )
            retval = new BreakLoopNode( peekLoop() );
        else
            retval = new ContinueLoopNode( peekLoop() );

        if ( peekLoop()==null ) {
            errorMsg( t, t.getID()==PASCLScanner.T_BREAK
                      ?"'BREAK' outside loop"
                      :"'CONTINUE' outside loop" );
            recover( PASCLScanner.T_EOS );
            retval = ScriptNode.NULL;
        } else {
            t = tr.nextToken();
            if ( t.getID()!=PASCLScanner.T_EOS ) {
                errorMsg( t, "';' expected, found '"+t.getText()+"'" );
                recover( PASCLScanner.T_EOS );
            }
        }
        return retval;
    }

    protected ScriptNode p_if_statement() {
        Token t = tr.nextToken();
        ScriptNode retval;

        if ( t.getID()==PASCLScanner.T_IF ) {
            retval = new IfScriptNode();
            retval.addArg( 0, p_expression() );
            t = tr.nextToken();
            if ( t.getID()==PASCLScanner.T_THEN ) {
                retval.addArg( 1, p_statement() );
                t = tr.nextToken();
                if ( t.getID()==PASCLScanner.T_ELSE )
                    retval.addArg( 2, p_statement() );
                else
                    tr.ungetToken( t );
            } else {
                errorMsg( t, "'THEN' expected, found '"+t.getText()+"'" );
                retval = ScriptNode.NULL;
            }
        } else {
            tr.ungetToken( t );
            retval = null;
        }

        return retval;
    }

    protected ScriptNode p_while_statement() {
        Token t = tr.nextToken();
        ScriptNode retval;

        if ( t.getID()==PASCLScanner.T_WHILE ) {
            retval = pushLoop ( new WhileScriptNode() );
            retval.addArg( 0, p_expression() );
            t = tr.nextToken();
            if ( t.getID()==PASCLScanner.T_DO )
                retval.addArg( 1, p_statement() );
            else {
                errorMsg( t, "'DO' expected, found '"+t.getText()+"'" );
                retval = ScriptNode.NULL;
            }
            popLoop();
        } else {
            tr.ungetToken( t );
            retval = null;
        }

        return retval;
    }

    protected ScriptNode p_loop_statement() {
        Token t = tr.nextToken();
        LoopScriptNode retval;

        if ( t.getID()==PASCLScanner.T_LOOP ) {
            retval = pushLoop( new UnconditionalLoopScriptNode() );
            retval.addArg( 0, p_statement() );
            popLoop();
        } else {
            tr.ungetToken( t );
            retval = null;
        }

        return retval;
    }

    protected ScriptNode p_case_statement() {
        Token t = tr.nextToken();
        ScriptNode retval;

        if ( t.getID()==PASCLScanner.T_CASE ) {
            retval = new CaseScriptNode();
            retval.addArg( 0, p_expression() );
            t = tr.nextToken();
            if ( t.getID()!=PASCLScanner.T_OF ) {
                errorMsg( t, "'OF' expected, found '"+t.getText()+"'" );
                return ScriptNode.NULL;
            }
            int i=0;
            while ( true ) {
                t = tr.peekToken();
                if ( t.getID()==PASCLScanner.T_END ||
                     t.getID()==PASCLScanner.T_ELSE ||
                     t==Token.EOF )
                    break;
                retval.addArg( ++i, p_expression() );
                t = tr.nextToken();
                if ( t.getID()!=PASCLScanner.T_COLON ) {
                    errorMsg( t, "':' expected, found '"+t.getText()+"'" );
                    return ScriptNode.NULL;
                }
                retval.addArg( ++i, p_statement() );
            }
            t = tr.nextToken();
            if ( t.getID()==PASCLScanner.T_ELSE ) {
                retval.addArg( ++i, p_statement() );
                t = tr.nextToken();
            }
            if ( t.getID()!=PASCLScanner.T_END ) {
                errorMsg( t, "'END' expected, found '"+t.getText()+"'" );
                retval = ScriptNode.NULL;
            }
        } else {
            tr.ungetToken( t );
            retval = null;
        }

        return retval;
    }

    protected ScriptNode p_for_statement() {
        Token t = tr.nextToken();
        ScriptNode retval = null;

        if ( t.getID()==PASCLScanner.T_FOR ) {
            ScriptNode var = p_variable();
            if ( var==null ) {
                errorMsg( t, "FOR loop: lvalue expression expected" );
                recover( PASCLScanner.T_END );
                return ScriptNode.NULL;
            }

            ScriptNode op = p_assignop();
            if ( op!=null ) {
                retval = new ForScriptNode( (LValueScriptNode)var );
                pushLoop( (LoopScriptNode)retval );
                op.addArg( 0, var );
                op.addArg( 1, p_expression() );
                retval.addArg( 0, op );

                t = tr.nextToken();
                if ( t.getID()==PASCLScanner.T_TO ) {
                    retval.addArg( 1, p_expression() );
                    t = tr.nextToken();
                    if ( t.getID()==PASCLScanner.T_DO ) {
                        retval.addArg( 2, p_statement() );
                    } else {
                        errorMsg( t, "'DO' expected, found '"
                                  +t.getText()+"'" );
                        recover( PASCLScanner.T_END );
                        retval = ScriptNode.NULL;
                    }
                } else {
                    errorMsg( t, "'TO' expected, found '"+t.getText()+"'" );
                    recover( PASCLScanner.T_END );
                    retval = ScriptNode.NULL;
                }
                popLoop();
            } else {
                t = tr.nextToken();
                if ( t.getID()==PASCLScanner.T_IN ) {
                    retval = new ForeachScriptNode( (LValueScriptNode)var );
                    pushLoop( (LoopScriptNode)retval );
                    retval.addArg( 0, p_expression() );
                    t = tr.nextToken();
                    if ( t.getID()==PASCLScanner.T_DO ) {
                        retval.addArg( 1, p_statement() );
                    } else {
                        errorMsg( t, "'DO' expected, found '"
                                  +t.getText()+"'" );
                        recover( PASCLScanner.T_END );
                        retval = ScriptNode.NULL;
                    }
                    popLoop();
                } else {
                    errorMsg( t, "':=' or 'in' expected, found '"
                              +t.getText()+"'" );
                    recover( PASCLScanner.T_END );
                    retval = ScriptNode.NULL;
                }
            }

        } else
            tr.ungetToken( t );

        return retval;
    }

    protected ScriptNode p_document_variable() {
        Token t = tr.nextToken();
        ScriptNode retval = ScriptNode.NULL;

        if ( t.getID()!=PASCLScanner.T_LT ) {
            errorMsg( t, "'<' expected, found '"+t.getText()+"'" );
            return retval;
        }

        t = tr.nextToken();
        if ( t.getID()==PASCLScanner.T_IDENT ) {
            ModelTable.ModelEntry m = models.lookup( t.getText() );
            retval = new VarScriptNode( new ModelDataObj( m ) );
        } else if ( t.getID()==PASCLScanner.T_MULT ) {
            retval = new AllWidgetsFunctionNode( interpreter );
        } else {
            errorMsg( t, "Identifier expected, found '"+t.getText()+"'" );
            recover( PASCLScanner.T_EOS );
            return retval;
        }

        t = tr.nextToken();
        if ( t.getID()!=PASCLScanner.T_GT ) {
            retval = ScriptNode.NULL;
            errorMsg( t, "'>' expected, found '"+t.getText()+"'" );
            recover( PASCLScanner.T_EOS );
        }
        
        return retval;
    }

    protected ScriptNode p_method() {
        Token t = tr.nextToken();

        if ( t.getID()!=PASCLScanner.T_DOT ) {
            tr.ungetToken( t );
            return ScriptNode.NULL;
        }
        return p_function();
    }

    protected ScriptNode p_function() {
        Token t = tr.nextToken();

        if ( t.getID()!=PASCLScanner.T_IDENT ) {
            tr.ungetToken( t );
            return ScriptNode.NULL;
        }
        return p_function( t.getText() );
    }

    protected ScriptNode p_function( String ident ) {
        Token t = tr.nextToken();
        ScriptNode retval;

        retval = ftable.create( ident );
        if ( retval==null ) {
            retval = new CallFunctionNode( interpreter, ident );
        }

        if ( t.getID()==PASCLScanner.T_LPAREN ) {
            p_expression_list( retval );
            t = tr.nextToken();
            if ( t.getID()!=PASCLScanner.T_RPAREN ) {
                errorMsg( t, "')' expected, found '"+t.getText()+"'" );
                recover( PASCLScanner.T_EOS );
            }
        } else {
            errorMsg( t, "'(' expected, found '"+t.getText()+"'" );
            recover( PASCLScanner.T_EOS );
        }

        return retval;
    }

    protected ScriptNode p_blockstatement() {
        Token t = tr.nextToken();
        ScriptNode retval;

        if ( t.getID()==PASCLScanner.T_BEGIN ) {
            retval = p_statements();
            t = tr.nextToken();
            if ( t.getID()!=PASCLScanner.T_END ) {
                errorMsg( t, "'END' expected, found '"+t.getText()+"'" );
                recover( PASCLScanner.T_END );
                tr.nextToken();
            }
        } else {
            tr.ungetToken( t );
            retval = p_statement();
        }
        return retval;
    }

    protected ScriptNode p_variable() {
        Token t = tr.nextToken();

        if ( t.getID()==PASCLScanner.T_IDENT ) {
            return p_variable( t );
        } else {
            tr.ungetToken( t );
            return null;
        }
    }

    protected ScriptNode p_variable( Token t ) {
        if ( locals!=null && locals.hasVar( t.getText() ) )
            return new LocalVarScriptNode( script.getStack(),
                                           locals.getID( t.getText() ) );
        else
            return new VarScriptNode( new VarDataObj( vars,
                                                      t.getText() ) );
    }
    
    protected ScriptNode p_statements() {
        return p_statements( null );
    }

    protected ScriptNode p_statements( StatementNode node ) {
        Token t = tr.peekToken();
        ScriptNode retval = (node==null)?ScriptNode.NULL:node;

        if ( t==Token.EOF || t.getID()==PASCLScanner.T_END )
            return retval;

        if ( node==null )
            retval = new StatementNode( peekLoop() );

        while ( t!=Token.EOF ) {
            ScriptNode stmt = p_statement();
            if ( stmt!=null && stmt!=ScriptNode.NULL )
                retval.addArg( -1, stmt );
            t = tr.peekToken();
            if ( t.getID()==PASCLScanner.T_END )
                break;
        }
        return retval;
    }

    protected void p_expression_list( ScriptNode node ) {
        p_expression_list( node, 0 );
    }

    protected void p_expression_list( ScriptNode node, int index ) {
        Token t = tr.peekToken();

        while ( t!=Token.EOF ) {
            if ( t.getID()==PASCLScanner.T_RPAREN
                 || t.getID()==PASCLScanner.T_RBRACKET
                 || t.getID()==PASCLScanner.T_RCURLY )
                break;

            ScriptNode expr = p_expression();
            if ( !node.addArg( index++, expr ) ) {
                if ( node instanceof FunctionNode ) {
                    errorMsg( t, "too many arguments in function "
                              +((FunctionNode)node).getName()+"()" );
                } else {
                    errorMsg( t, "too many arguments in expression list" );
                }
            }

            t = tr.nextToken();

            switch( t.getID() ) {
            case PASCLScanner.T_COMMA:
                break;
            case PASCLScanner.T_RPAREN:
            case PASCLScanner.T_RBRACKET:
            case PASCLScanner.T_RCURLY:
                tr.ungetToken( t );
                break;
            default:
                errorMsg( t, "',' or closing parenthesis expected, found '"
                          +t.getText()+"'" );
                recover( PASCLScanner.T_EOS );
                return;
            }
        }
    }

    protected ScriptNode p_expression() {
        ScriptNode retval = p_relop_expr();
        ScriptNode op = p_boolop();
        while ( op!=null ) {
            op.addArg( 0, retval );
            retval = op;
            op.addArg( 1, p_relop_expr() );
            op = p_boolop();
        }
        return retval;
    }

    protected ScriptNode p_relop_expr() {
        ScriptNode retval = p_addop_expr();
        ScriptNode op = p_relop();
        if ( op!=null ) {
            op.addArg( 0, retval );
            retval = op;
            op.addArg( 1, p_addop_expr() );
        }
        return retval;
    }

    protected ScriptNode p_addop_expr() {
        ScriptNode retval;

        Token t = tr.nextToken();

        switch ( t.getID() ) {
        case PASCLScanner.T_PLUS:
            retval = p_term();
            break;
        case PASCLScanner.T_MINUS:
            retval = new NegFunctionNode();
            retval.addArg( 0, p_term() );
            break;
        default:
            tr.ungetToken( t );
            retval = p_term();
            break;
        }

        ScriptNode op = p_addop();
        while ( op!=null ) {
            op.addArg( 0, retval );
            retval = op;
            op.addArg( 1, p_term() );
            op = p_addop();
        }
        return retval;
    }

    protected ScriptNode p_term() {
        ScriptNode retval = p_factor();
        ScriptNode op = p_mulop();
        while ( op!=null ) {
            op.addArg( 0, retval );
            retval = op;
            op.addArg( 1, p_factor() );
            op = p_mulop();
        }
        return retval;
    }

    protected ScriptNode p_factor() {
        ScriptNode retval;
        Token t = tr.nextToken();

        switch ( t.getID() ) {
        case PASCLScanner.T_LPAREN:
            retval = p_expression();
            t = tr.nextToken();
            if ( t.getID()!=PASCLScanner.T_RPAREN ) {
                errorMsg( t, "')' expected, found '"+t.getText()+"'" );
                recover( PASCLScanner.T_EOS );
            }
            break;
        case PASCLScanner.T_INTEGER:
            retval = new ConstScriptNode( new IntDataObj( t.getIntValue() ) );
            break;
        case PASCLScanner.T_REAL:
            retval = new ConstScriptNode( new RealDataObj( t.getRealValue() ) );
            break;
        case PASCLScanner.T_LT:
            tr.ungetToken( t );
            retval = p_document_variable();
            break;
        case PASCLScanner.T_IDENT:
            Token tt = tr.peekToken();
            if ( tt.getID()==PASCLScanner.T_LPAREN )
                retval = p_function( t.getText() );
            else
                retval = p_variable( t );
            break;
        case PASCLScanner.T_STRING:
            retval = new ConstScriptNode( new StringDataObj( t.getText() ) );
            break;
        case PASCLScanner.T_NOT:
            retval = new NotFunctionNode();
            retval.addArg( 0, p_factor() );
            break;
        case PASCLScanner.T_BINNOT:
            retval = new BinNotFunctionNode();
            retval.addArg( 0, p_factor() );
            break;
        case PASCLScanner.T_TICK:
            retval = new CloneFunctionNode();
            retval.addArg( 0, p_factor() );
            break;
        case PASCLScanner.T_LCURLY:
            retval = new ArrayScriptNode();
            p_expression_list( retval );
            t = tr.nextToken();
            if ( t.getID()!=PASCLScanner.T_RCURLY ) {
                errorMsg( t, "'}' expected, found '"+t.getText()+"'" );
                recover( PASCLScanner.T_EOS );
            }
            break;
        default:
            tr.ungetToken( t );
            retval = ScriptNode.NULL;
            break;
        }

        if ( retval!=ScriptNode.NULL ) {
            while ( true ) {
                t = tr.nextToken();
                if ( t.getID()==PASCLScanner.T_DOT ) {
                    tr.ungetToken( t );
                    ScriptNode m = p_method();
                    if ( m==ScriptNode.NULL ) {
                        errorMsg( t, "Method expected, found '"
                                  +t.getText()+"'" );
                        recover( PASCLScanner.T_EOS );
                        retval = ScriptNode.NULL;
                    } else if ( !(m instanceof MethodNode) ) {
                        errorMsg( t, "Not a method: '"+
                                  ((FunctionNode)m).getName()+"'" );
                        retval = ScriptNode.NULL;
                    } else {
                        retval = new ApplyMethodScriptNode( retval,
                                                            (MethodNode)m );
                    }
                } else if ( t.getID()==PASCLScanner.T_LBRACKET ) {
                    ScriptNode tmp = new VarArrayScriptNode( retval,
                                                             p_expression() );
                    t = tr.nextToken();
                    if ( t.getID()!=PASCLScanner.T_RBRACKET ) {
                        errorMsg( t, "']' expected, found '"+t.getText()+"'" );
                        recover( PASCLScanner.T_EOS );
                        return ScriptNode.NULL;
                    }
                    retval = tmp;
                } else {
                    tr.ungetToken( t );
                    break;
                }
            }
        }

        return retval;
    }

    protected ScriptNode p_boolop() {
        Token t = tr.nextToken();

        switch ( t.getID() ) {
        case PASCLScanner.T_AND:
            return new AndFunctionNode();
        case PASCLScanner.T_OR:
            return new OrFunctionNode();
        case PASCLScanner.T_XOR:
            return new XorFunctionNode();
        default:
            tr.ungetToken( t );
        }
        return null;
    }

    protected ScriptNode p_relop() {
        Token t = tr.nextToken();

        switch ( t.getID() ) {
        case PASCLScanner.T_GT:
            return new GTFunctionNode();
        case PASCLScanner.T_LT:
            return new LTFunctionNode();
        case PASCLScanner.T_GE:
            return new GEFunctionNode();
        case PASCLScanner.T_LE:
            return new LEFunctionNode();
        case PASCLScanner.T_EQ:
            return new EQFunctionNode();
        case PASCLScanner.T_NE:
            return new NEFunctionNode();
        default:
            tr.ungetToken( t );
        }
        return null;
    }

    protected ScriptNode p_addop() {
        Token t = tr.nextToken();

        switch ( t.getID() ) {
        case PASCLScanner.T_PLUS:
            return new AddFunctionNode();
        case PASCLScanner.T_MINUS:
            return new SubFunctionNode();
        default:
            tr.ungetToken( t );
        }
        return null;
    }

    protected ScriptNode p_mulop() {
        Token t = tr.nextToken();

        switch ( t.getID() ) {
        case PASCLScanner.T_MULT:
            return new MultFunctionNode();
        case PASCLScanner.T_DIV:
            return new DivFunctionNode();
        case PASCLScanner.T_MOD:
            return new ModFunctionNode();
        case PASCLScanner.T_POW:
            return new PowerFunctionNode();
        case PASCLScanner.T_SHL:
            return new ShiftLeftFunctionNode();
        case PASCLScanner.T_SHR:
            return new ShiftRightFunctionNode();
        case PASCLScanner.T_BINOR:
            return new BinOrFunctionNode();
        case PASCLScanner.T_BINAND:
            return new BinAndFunctionNode();
        case PASCLScanner.T_BINXOR:
            return new BinXorFunctionNode();
        default:
            tr.ungetToken( t );
        }
        return null;
    }

    protected ScriptNode p_assignop() {
        Token t = tr.nextToken();

        switch ( t.getID() ) {
        case PASCLScanner.T_ASSIGN:
            return new AssignFunctionNode();
        case PASCLScanner.T_ADDASSIGN:
            return new IncFunctionNode();
        case PASCLScanner.T_SUBASSIGN:
            return new DecFunctionNode();
        case PASCLScanner.T_MULTASSIGN:
            return new MultAssignFunctionNode();
        case PASCLScanner.T_DIVASSIGN:
            return new DivAssignFunctionNode();
        default:
            tr.ungetToken( t );
        }
        return null;
    }
}

class ConstScriptNode extends ScriptNode {
    private DataObj data;

    public ConstScriptNode( DataObj data ) {
        this.data = (data==null)?DataObj.NULL:data;
    }

    public boolean isTrue() {
        return data.isTrue();
    }

    public boolean isConst() {
        return data.isConst();
    }

    public DataObj eval() {
        return data;
    }

    public String toString() {
        return data.toString();
    }
}

class ArrayScriptNode extends VarArgFunctionNode {
    public DataObj eval() {
        ArrayDataObj a = new ArrayDataObj( getArgCount() );
        for ( int i=0; i<getArgCount(); i++ )
            a.push( getArg( i ).eval() );
        return a;
    }

    public String toString() {
        return "{ "+super.toString()+"}";
    }
}

class IfScriptNode extends ScriptNode {
    private ScriptNode condition = ScriptNode.NULL;
    private ScriptNode ifbranch = ScriptNode.NULL;
    private ScriptNode elsebranch = ScriptNode.NULL;

    public boolean addArg( int idx, ScriptNode arg ) {
        if ( arg==null )
            arg = ScriptNode.NULL;
        switch ( idx ) {
        case 0: condition = arg; break;
        case 1: ifbranch = arg; break;
        case 2: elsebranch = arg; break;
        default: return false;
        }
        return true;
    }

    public boolean isConst() {
        return condition.isConst() &&
            (condition.eval().isTrue()
             ?ifbranch.isConst()
             :elsebranch.isConst());
    }

    public DataObj eval() {
        if ( condition.eval().isTrue() )
            return ifbranch.eval();
        else
            return elsebranch.eval();
    }

    public String toString() {
        return "IF ("+condition.toString()
            +") THEN "+ifbranch.toString()
            +(elsebranch!=ScriptNode.NULL?(" ELSE "+elsebranch.toString()):"");
    }
}

abstract class LoopScriptNode extends ScriptNode {
    private final static int CLEAR = 0;
    private final static int BREAK = 1;
    private final static int CONTINUE = 2;
    private int break_event = CLEAR;

    public final void doBreak() {
        break_event = BREAK;
    }

    public final void doContinue() {
        break_event = CONTINUE;
    }

    public final boolean breakOccured() {
        return break_event!=0;
    }

    public final boolean isBreak() {
        return break_event==BREAK;
    }

    public final boolean isContinue() {
        return break_event==CONTINUE;
    }

    protected final void clearBreak() {
        break_event = CLEAR;
    }
}

class WhileScriptNode extends LoopScriptNode {
    private ScriptNode condition = ScriptNode.NULL;
    private ScriptNode body = ScriptNode.NULL;

    public boolean addArg( int idx, ScriptNode arg ) {
        if ( arg==null )
            arg = ScriptNode.NULL;
        switch ( idx ) {
        case 0: condition = arg; break;
        case 1: body = arg; break;
        default: return false;
        }
        return true;
    }

    public boolean isConst() {
        return false;
    }

    public DataObj eval() {
        clearBreak();
        while ( !isBreak() && condition.eval().isTrue() ) {
            clearBreak();
            body.eval();
        }
        return DataObj.NULL;
    }

    public String toString() {
        return "WHILE ("+condition.toString()+") DO "+body.toString();
    }
}

class UnconditionalLoopScriptNode extends LoopScriptNode {
    private ScriptNode body = ScriptNode.NULL;

    public boolean addArg( int idx, ScriptNode arg ) {
        if ( arg==null )
            arg = ScriptNode.NULL;
        switch ( idx ) {
        case 0: body = arg; break;
        default: return false;
        }
        return true;
    }

    public boolean isConst() {
        return false;
    }

    public DataObj eval() {
        do {
            clearBreak();
            body.eval();
        } while ( !isBreak() );
        return DataObj.NULL;
    }

    public String toString() {
        return "LOOP "+body.toString();
    }
}

class ForScriptNode extends LoopScriptNode {
    private ScriptNode start = ScriptNode.NULL;
    private ScriptNode end = ScriptNode.NULL;
    private ScriptNode body = ScriptNode.NULL;
    private LValueScriptNode var;

    public ForScriptNode( LValueScriptNode var ) {
        this.var = var;
    }

    public boolean addArg( int idx, ScriptNode arg ) {
        if ( arg==null )
            arg = ScriptNode.NULL;
        switch ( idx ) {
        case 0: start = arg; break;
        case 1: end = arg; break;
        case 2: body = arg; break;
        default: return false;
        }
        return true;
    }

    public boolean isConst() {
        return false;
    }

    public DataObj eval() {
        long i = start.eval().getIntValue();
        long e = end.eval().getIntValue();

        clearBreak();

        if ( i<=e ) {
            while ( !isBreak() && i<=e ) {
                clearBreak();
                var.setValue( new IntDataObj( i ) );
                body.eval();
                i += 1;
            }
        } else {
            while ( !isBreak() && i>=e ) {
                clearBreak();
                var.setValue( new IntDataObj( i ) );
                body.eval();
                i -= 1;
            }
        }

        return DataObj.NULL;
    }

    public String toString() {
        return "FOR ("+start.toString()+") TO ("
            + end.toString() + ") DO "+body.toString();
    }
}

class ForeachScriptNode extends LoopScriptNode {
    private ScriptNode array = ScriptNode.NULL;
    private ScriptNode body = ScriptNode.NULL;
    private LValueScriptNode var;

    public ForeachScriptNode( LValueScriptNode var ) {
        this.var = var;
    }

    public boolean addArg( int idx, ScriptNode arg ) {
        if ( arg==null )
            arg = ScriptNode.NULL;
        switch ( idx ) {
        case 0: array = arg; break;
        case 1: body = arg; break;
        default: return false;
        }
        return true;
    }

    public boolean isConst() {
        return false;
    }

    public DataObj eval() {
        DataObj o = array.eval();

        if ( o instanceof ArrayDataObj ) {
            ArrayDataObj a = (ArrayDataObj)o;

            clearBreak();

            for ( int i=0; !isBreak() && i<a.getSize(); i++ ) {
                o = a.getValue( i );
                if ( o==DataObj.NULL )
                    continue;
                clearBreak();
                var.setValue( o );
                body.eval();
            }
        } else {
            var.setValue( o );
            body.eval();
        }

        return DataObj.NULL;
    }

    public String toString() {
        return "FOREACH ("+array.toString()+") DO "+body.toString();
    }
}

class BreakLoopNode extends ScriptNode {
    private LoopScriptNode loop;

    public BreakLoopNode( LoopScriptNode loop ) {
        this.loop = loop;
    }

    public DataObj eval() {
        if ( loop!=null )
            loop.doBreak();
        return DataObj.NULL;
    }

    public String toString() {
        return "BREAK";
    }
}

class ContinueLoopNode extends ScriptNode {
    private LoopScriptNode loop;

    public ContinueLoopNode( LoopScriptNode loop ) {
        this.loop = loop;
    }

    public DataObj eval() {
        if ( loop!=null )
            loop.doContinue();
        return DataObj.NULL;
    }

    public String toString() {
        return "CONTINUE";
    }
}

class CaseScriptNode extends VarArgFunctionNode {
    public DataObj eval() {
        DataObj o = getArg( 0 ).eval();

        for ( int i=1; getArg( i )!=ScriptNode.NULL; i+=2 ) {
            ScriptNode p = getArg( i );
            if ( o.op_cmp( p.eval() )==0 ) {
                getArg( i+1 ).eval();
                break;
            }
        }
        return DataObj.NULL;
    }

    public String getName() {
        return "CASE";
    }
}

abstract class StatementModifierScriptNode extends ScriptNode {
    protected PASCLInterpreter interpreter;
    protected ScriptNode body = ScriptNode.NULL;

    public StatementModifierScriptNode( PASCLInterpreter interpreter ) {
        this.interpreter = interpreter;
    }

    public boolean addArg( int idx, ScriptNode arg ) {
        if ( arg==null )
            arg = ScriptNode.NULL;
        switch ( idx ) {
        case 0: body = arg; break;
        default: return false;
        }
        return true;
    }

    public boolean isConst() {
        return body.isConst();
    }
}

class LockedScriptNode extends StatementModifierScriptNode {
    public LockedScriptNode( PASCLInterpreter interpreter ) {
        super( interpreter );
    }

    public DataObj eval() {
        if ( body!=ScriptNode.NULL ) {
            Document doc = interpreter.getDocument();
            if ( doc!=null ) {
                doc.beginTransaction();
                try {
                    body.eval();
                } finally {
                    doc.endTransaction();
                }
            } else
                body.eval();
        }
        return DataObj.NULL;
    }

    public String toString() {
        return "LOCKED "+body.toString();
    }
}

class TimedScriptNode extends StatementModifierScriptNode {
    protected ScriptNode step = ScriptNode.NULL;
    protected boolean speedWarning = true;
    protected int speedWarnings = 0;
    protected int delaySum = 0;
    protected int tightSum = 0;

    public TimedScriptNode( PASCLInterpreter interpreter ) {
        super( interpreter );
    }

    public void setTimestep( ScriptNode n ) {
        step = n;
    }

    public DataObj eval() {
        if ( interpreter!=null ) {
            long dt;
            if ( step!=ScriptNode.NULL )
                dt = step.eval().getIntValue();
            else
                dt = interpreter.getTimestep();
            long stop = interpreter.getTimestamp()+dt;
            Document doc = interpreter.getDocument();
            if ( doc!=null ) {
                try {
                    doc.beginTransaction();
                    body.eval();
                } finally {
                    doc.endTransaction();
                }
            } else
                body.eval();
            if ( interpreter.getScript().isStepMode() ) {
                interpreter.fireEvent( new PASCLEvent( this,
                                                       PASCLEvent.RUNTIME_PAUSE_EVENT,
                                                       "Execution paused" ) );
                while ( interpreter.getScript().holdInStepMode() ) {
                    try {
                        Thread.sleep( 20 );
                    } catch( InterruptedException e ) {
                        if ( interpreter.getScript().stopped() )
                            throw new ExecutionStoppedException( this );
                        break;
                    }
                }
                interpreter.fireEvent( new PASCLEvent( this,
                                                       PASCLEvent.RUNTIME_RESUME_EVENT,
                                                       "Execution resumed" ) );
            }
            long delay = stop-interpreter.getTimestamp();
            if ( delay>0 ) {
                try {
                    Thread.sleep( delay );
                } catch( InterruptedException e ) {
                    if ( interpreter.getScript().stopped() )
                        throw new ExecutionStoppedException( this );
                }
            } else if ( speedWarning && delay<0 ) {
                if ( ++speedWarnings>=8 ) {
                    interpreter.fireEvent( new PASCLEvent( this,
                                                           PASCLEvent.RUNTIME_WARNING_EVENT,
                                                           "Warning: timed loop too tight by "
                                                           +(int)((tightSum*100.0)/(delaySum==0?1:delaySum))
                                                           +"%, increase timestep" ) );
                    speedWarning = false;
                } else {
                    delaySum += dt;
                    tightSum += -delay;
                }
            }
        } else
            body.eval();
        return DataObj.NULL;
    }

    public String toString() {
        return "TIMED "+body.toString();
    }
}

class StopScriptNode extends ScriptNode {
    private PASCLInterpreter interpreter;
    private ScriptNode node;

    public StopScriptNode( PASCLInterpreter interpreter, ScriptNode node ) {
        this.interpreter = interpreter;
        this.node = node;
    }

    public DataObj eval() {
        boolean paused = false;
        Document doc = interpreter.getDocument();
        Script script = interpreter.getScript();

        script.dispatchModelEvents();
        try {
            while ( true ) {
                if ( script.stopped() )
                    throw new ExecutionStoppedException( this );
                if ( script.paused() ) {
                    if ( !paused ) {
                        doc.pauseAsyncTransactions();
                        interpreter.fireEvent( new PASCLEvent( this,
                                             PASCLEvent.RUNTIME_PAUSE_EVENT,
                                             "Execution paused" ) );
                        paused = true;
                    }
                    try {
                        Thread.sleep( 100 );
                    } catch( InterruptedException e ) {
                    }
                    continue;
                }
                break;
            }
        } finally {
            if ( paused ) {
                doc.resumeAsyncTransactions();
                interpreter.fireEvent( new PASCLEvent( this,
                                            PASCLEvent.RUNTIME_RESUME_EVENT,
                                            "Execution resumed" ) );
            }
        }

        return node.eval();
    }

    public String toString() {
        return node.toString();
    }
}

class ApplyMethodScriptNode extends ScriptNode {
    private ScriptNode obj;
    private MethodNode method;

    public ApplyMethodScriptNode( ScriptNode obj, MethodNode method ) {
        this.obj = obj;
        this.method = method;
    }

    public DataObj eval() {
        return eval( obj.eval() );
    }

    protected DataObj eval( DataObj o ) {
        if ( o instanceof ArrayDataObj ) {
            Object obj[] = ((ArrayDataObj)o).toArray();
            DataObj res[] = new DataObj[obj.length];
            for ( int i=0; i<obj.length; i++ )
                res[i] = eval( (DataObj)obj[i] );
            return new ArrayDataObj( res );
        } else {
            return method.eval( o );
        }
    }

    public String toString() {
        return obj.toString()+"."+method.toString();
    }
}

class CallFunctionNode extends VarArgFunctionNode {
    private PASCLInterpreter interpreter;
    private String ident;
    private UserdefinedFunctionNode body = null;

    public CallFunctionNode( PASCLInterpreter interpreter, String ident ) {
        this.interpreter = interpreter;
        this.ident = ident;
    }

    public DataObj eval() {
        if ( body==null ) {
            FunctionNode n = interpreter.getBuiltInFunctions().get( ident );
            if ( n instanceof UserdefinedFunctionNode )
                body = (UserdefinedFunctionNode)n;
            if ( body==null ) {
                interpreter.fireEvent( new PASCLEvent( this,
                                            PASCLEvent.RUNTIME_ERROR_EVENT,
                                            "undefined subroutine '"
                                            +ident+"'" ) );
                throw new ExecutionStoppedException( this );
            }
        }
        return body.eval( this );
    }

    public String toString() {
        return "CALL "+ident+"()";
    }
}

class SubBodyScriptNode extends LoopScriptNode {
    private ScriptNode body = ScriptNode.NULL;

    public SubBodyScriptNode( ScriptNode body ) {
        this.body = body;
        if ( body instanceof StatementNode )
            ((StatementNode)body).setLoop( this );
    }

    public boolean addArg( int idx, ScriptNode arg ) {
        return false;
    }

    public boolean isConst() {
        return false;
    }

    public DataObj eval() {
        clearBreak();
        return body.eval();
    }

    public String toString() {
        return body.toString();
    }
}

class UserdefinedFunctionNode extends VarArgFunctionNode {
    private Script script;
    private String ident;
    private ScriptNode body = ScriptNode.NULL;
    private DataObj retval = null;
    private LocalVarTable locals = null;
    //private VarTable.VarEntry[] vars = null;
    private DataObj[] args = null;
    private int stackFrameSize = 0;

    public UserdefinedFunctionNode( Script script, String ident, LocalVarTable locals ) {
        this.script = script;
        this.ident = ident;
        this.locals = locals;
    }

    public void setBody( ScriptNode node ) {
        this.body = new SubBodyScriptNode( node );
    }

    public DataObj eval( CallFunctionNode caller ) {
        retval = null;
        LocalVarStack stack = script.getStack();
        try {
            pushParams( caller );
            DataObj val = body.eval();
            if ( retval==null )
                retval = val;
        } finally {
            stack.leave();
        }
        return retval;
    }

    public void doReturn( DataObj data ) {
        retval = data;
        ((SubBodyScriptNode)body).doBreak();
    }

    protected void pushParams( CallFunctionNode caller ) {
        LocalVarStack stack = script.getStack();
        if ( args==null || getArgCount()!=args.length )
            args = new DataObj[ getArgCount() ];
        for ( int i=0; i<getArgCount(); i++ ) {
            args[i] = caller.getArg( i ).eval();
        }
        stack.enter( locals.getFrameSize() );
        for ( int i=0; i<getArgCount(); i++ ) {
            stack.set( i, args[i] );
        }
    }

    public DataObj eval() {
        return DataObj.NULL;
    }

    public String getName() {
        return ident;
    }

    public String toString() {
        return "SUB "+ident+"()"+body.toString();
    }
}

class ReturnFromSubNode extends UnaryFunctionNode {
    private UserdefinedFunctionNode sub;

    public ReturnFromSubNode( UserdefinedFunctionNode sub ) {
        this.sub = sub;
    }

    public DataObj eval() {
        DataObj retval = getArg( 0 ).eval();
        sub.doReturn( retval );
        return retval;
    }

    public String toString() {
        return "RETURN "+super.toString();
    }
}

class LocalVarScriptNode extends LValueScriptNode {
    protected LocalVarStack stack;
    protected int id;

    public LocalVarScriptNode( LocalVarStack stack, int id ) {
        this.stack = stack;
        this.id = id;
    }
    
    public boolean isTrue() {
        return eval().isTrue();
    }

    public boolean isConst() {
        return false;
    }

    public DataObj eval() {
        //System.out.println( "getLocal: "+id+" value="+stack.get( id ) );
        return stack.get( id );
    }

    public void setValue( DataObj value ) {
        //System.out.println( "setLocal: "+id+" value="+value );
        stack.set( id, value );
    }

    public String getName() {
        return "localvar("+id+")";
    }

    public String toString() {
        return getName();
    }
}

class LocalVarTable {
    private Hashtable vars = new Hashtable();

    public int getFrameSize() {
        return vars.size();
    }
    
    public boolean hasVar( String varname ) {
        return vars.containsKey( varname );
    }

    public int getID( String varname ) {
        try {
            Object o = vars.get( varname );
            if ( o==null ) {
                o = new Integer( vars.size() );
                vars.put( varname, o );
            }
            return ((Integer)o).intValue();
        } catch ( Exception e ) {
            System.err.println( "LocalVarTable: couldn't assign id for var '"+varname+"'" ); 
            return 0;
        }
    }
}
