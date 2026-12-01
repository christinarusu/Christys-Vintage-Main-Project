import {app} from './app.ts';

const port = Number(process.env.PORT ?? 3002);
app.listen(port, '0.0.0.0', () => {
    console.log(`qr-code listening on port ${port}`);
});
