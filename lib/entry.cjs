// MIT, original ZSH entry; reuse the author's file parser and stdio transport.
require('./cli.cjs').main(process.argv.slice(2)).catch(e=>{console.error(e.message);process.exitCode=1;});
